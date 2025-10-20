"""
LangGraph Builder - Dynamically constructs and executes workflow from JSON
"""
import json
import os
from typing import Dict, Any, List
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
import logging

# Import all agents
from agents.prospect_search import ProspectSearchAgent
from agents.enrichment import DataEnrichmentAgent
from agents.scoring import ScoringAgent
from agents.outreach_content import OutreachContentAgent
from agents.outreach_executor import OutreachExecutorAgent
from agents.response_tracker import ResponseTrackerAgent
from agents.feedback_trainer import FeedbackTrainerAgent

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class WorkflowState(dict):
    """State object that gets passed between nodes"""
    pass


class LangGraphBuilder:
    """Builds and executes LangGraph from workflow.json"""
    
    def __init__(self, workflow_path: str = "workflow.json"):
        self.workflow_path = workflow_path
        self.workflow_config = None
        self.graph = None
        self.agent_map = {
            "ProspectSearchAgent": ProspectSearchAgent,
            "DataEnrichmentAgent": DataEnrichmentAgent,
            "ScoringAgent": ScoringAgent,
            "OutreachContentAgent": OutreachContentAgent,
            "OutreachExecutorAgent": OutreachExecutorAgent,
            "ResponseTrackerAgent": ResponseTrackerAgent,
            "FeedbackTrainerAgent": FeedbackTrainerAgent,
        }
        
    def load_workflow(self) -> Dict[str, Any]:
        """Load and validate workflow.json"""
        logger.info(f"Loading workflow from {self.workflow_path}")
        
        with open(self.workflow_path, 'r') as f:
            workflow = json.load(f)
        
        # Basic validation
        required_fields = ['workflow_name', 'steps']
        for field in required_fields:
            if field not in workflow:
                raise ValueError(f"Missing required field: {field}")
        
        logger.info(f"Loaded workflow: {workflow['workflow_name']}")
        logger.info(f"Number of steps: {len(workflow['steps'])}")
        
        self.workflow_config = workflow
        return workflow
    
    def replace_env_vars(self, config: Dict) -> Dict:
        """Replace {{ENV_VAR}} placeholders with actual values"""
        config_str = json.dumps(config)
        
        # Replace all {{VAR}} with os.getenv('VAR')
        import re
        pattern = r'\{\{([A-Z_]+)\}\}'
        
        def replacer(match):
            env_var = match.group(1)
            value = os.getenv(env_var, '')
            if not value:
                logger.warning(f"Environment variable {env_var} not found")
            return value
        
        config_str = re.sub(pattern, replacer, config_str)
        return json.loads(config_str)
    
    def resolve_input_reference(self, ref: str, state: WorkflowState) -> Any:
        """Resolve {{step.output.field}} references"""
        if not isinstance(ref, str) or not ref.startswith('{{'):
            return ref
        
        # Remove {{ and }}
        ref = ref.strip('{}').strip()
        
        # Parse reference like "prospect_search.output.leads"
        parts = ref.split('.')
        
        value = state
        for i, part in enumerate(parts):
            if isinstance(value, dict):
                # Use None as default fallback instead of {}
                value = value.get(part, None)
                
                if value is None:
                    logger.warning(f"Could not resolve reference part '{part}' in '{ref}'")
                    
                    # If resolution failed at the end of the path, return a sensible default type
                    if i == len(parts) - 1:
                        # Heuristic: Check if the referenced field suggests a list (leads, messages, responses)
                        if part in ['leads', 'messages', 'responses', 'ranked_leads', 'sent_status']:
                            return [] 
                        # Or a dictionary (config, campaign_id, scoring_criteria)
                        return {}
                    
                    return None # Return None for intermediate failures
            else:
                logger.warning(f"Expected dict but got {type(value)} for '{part}' in '{ref}'")
                return None
        
        return value
    
    def resolve_inputs(self, inputs: Dict, state: WorkflowState) -> Dict:
        """Resolve all input references in the inputs dict"""
        resolved = {}
        for key, value in inputs.items():
            if isinstance(value, str) and '{{' in value:
                resolved_value = self.resolve_input_reference(value, state)
            # Add debug logging
                logger.info(f"Resolving {value} -> {type(resolved_value)}: {resolved_value}")
                resolved[key] = resolved_value
            elif isinstance(value, dict):
                resolved[key] = self.resolve_inputs(value, state)
            else:
                resolved[key] = value
        return resolved
    
    def create_node_function(self, step_config: Dict):
        """Create a node function for a given step"""
        step_id = step_config['id']
        agent_class_name = step_config['agent']
        
        # Get agent class
        agent_class = self.agent_map.get(agent_class_name)
        if not agent_class:
            raise ValueError(f"Unknown agent: {agent_class_name}")
        
        def node_function(state: WorkflowState) -> WorkflowState:
            logger.info(f"Executing node: {step_id}")
            
            # Resolve input references
            inputs = self.resolve_inputs(step_config.get('inputs', {}), state)
            
            # Replace env vars in tools
            tools = step_config.get('tools', [])
            tools = self.replace_env_vars({'tools': tools})['tools']
            
            # Initialize agent
            agent = agent_class(
                instructions=step_config.get('instructions', ''),
                tools=tools
            )
            
            # Execute agent
            try:
                result = agent.execute(inputs)
                
                # Store result in state
                if step_id not in state:
                    state[step_id] = {}
                state[step_id]['output'] = result
                
                logger.info(f"Node {step_id} completed successfully")
                return state
                
            except Exception as e:
                logger.error(f"Error in node {step_id}: {str(e)}")
                state[step_id] = {'output': {}, 'error': str(e)}
                return state
        
        return node_function
    
    def build_graph(self):
        """Build the LangGraph from workflow config"""
        if not self.workflow_config:
            self.load_workflow()
        
        logger.info("Building LangGraph...")
        
        # Create graph
        workflow = StateGraph(WorkflowState)
        
        steps = self.workflow_config['steps']
        
        # Add all nodes
        for step in steps:
            node_func = self.create_node_function(step)
            workflow.add_node(step['id'], node_func)
        
        # Add edges (sequential flow for now)
        workflow.set_entry_point(steps[0]['id'])
        
        for i in range(len(steps) - 1):
            workflow.add_edge(steps[i]['id'], steps[i+1]['id'])
        
        # Last node goes to END
        workflow.add_edge(steps[-1]['id'], END)
        
        self.graph = workflow.compile()
        logger.info("LangGraph built successfully!")
        
        return self.graph
    
    def execute(self, initial_state: Dict = None) -> Dict:
        """Execute the workflow"""
        if not self.graph:
            self.build_graph()
        
        logger.info("Starting workflow execution...")
        
        # Initialize state
        state = WorkflowState(initial_state or {})
        
        # Add config to state
        if 'config' in self.workflow_config:
            state['config'] = self.workflow_config['config']
        
        # Execute graph
        result = self.graph.invoke(state)
        
        logger.info("Workflow execution completed!")
        return result
    
    def visualize(self, output_path: str = "workflow_graph.png"):
        """Visualize the graph (optional)"""
        if not self.graph:
            self.build_graph()
        
        try:
            from IPython.display import Image, display
            display(Image(self.graph.get_graph().draw_mermaid_png()))
        except:
            logger.info("Could not visualize graph. Install graphviz for visualization.")


def main():
    """Main entry point"""
    print("=" * 60)
    print("LangGraph Prospect-to-Lead Workflow")
    print("=" * 60)
    
    # Build and execute workflow
    builder = LangGraphBuilder("workflow.json")
    builder.load_workflow()
    
    # Execute workflow
    result = builder.execute()
    
    # Print results
    print("\n" + "=" * 60)
    print("WORKFLOW RESULTS")
    print("=" * 60)
    
    if result:
        for step_id, step_result in result.items():
            if step_id != 'config' and isinstance(step_result, dict):
                print(f"\n{step_id.upper()}:")
                output = step_result.get('output', {})
                if output:
                    print(json.dumps(output, indent=2))
                else:
                    print("  No output generated")
    else:
        print("No results returned from workflow")
    
    print("\n" + "=" * 60)
    print("Workflow completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()