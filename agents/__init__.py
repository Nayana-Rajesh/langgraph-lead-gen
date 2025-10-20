"""
Base Agent class that all sub-agents inherit from
"""
import logging
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
import os

logger = logging.getLogger(__name__)


class BaseAgent:
    """Base class for all agents in the workflow"""
    
    def __init__(self, instructions: str, tools: List[Dict] = None):
        self.instructions = instructions
        self.tools = tools or []
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent logic
        Must be implemented by subclasses
        """
        raise NotImplementedError("Subclasses must implement execute()")
    
    def log(self, message: str, level: str = "info"):
        """Log a message"""
        if level == "info":
            logger.info(f"[{self.__class__.__name__}] {message}")
        elif level == "error":
            logger.error(f"[{self.__class__.__name__}] {message}")
        elif level == "warning":
            logger.warning(f"[{self.__class__.__name__}] {message}")
    
    def get_llm_response(self, prompt: str, context: Dict = None) -> str:
        """Get response from LLM"""
        try:
            messages = [
                ("system", self.instructions),
                ("human", prompt)
            ]
            
            if context:
                context_str = f"Context: {context}\n\n{prompt}"
                messages = [
                    ("system", self.instructions),
                    ("human", context_str)
                ]
            
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            self.log(f"LLM error: {str(e)}", "error")
            return ""