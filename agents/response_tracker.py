"""
Response Tracker Agent - Monitors email responses and engagement
"""
import requests
from typing import Dict, Any, List
from datetime import datetime
import random
from agents import BaseAgent


class ResponseTrackerAgent(BaseAgent):
    """Agent for tracking email responses and engagement"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Track responses for a campaign"""
        self.log("Starting response tracking...")
        
        campaign_id = inputs.get('campaign_id')
        
        if not campaign_id:
            self.log("No campaign ID provided", "warning")
            return {"responses": []}
        
        # Get API config
        api_config = None
        for tool in self.tools:
            if tool['name'] == 'ApolloAPI':
                api_config = tool['config']
                break
        
        if api_config and api_config.get('api_key'):
            responses = self._track_apollo(api_config, campaign_id)
        else:
            # Generate mock responses for demo
            responses = self._generate_mock_responses(campaign_id)
        
        # Calculate metrics
        metrics = self._calculate_metrics(responses)
        
        self.log(f"Tracked {len(responses)} responses")
        self.log(f"Open rate: {metrics['open_rate']}%, Reply rate: {metrics['reply_rate']}%")
        
        return {
            "responses": responses,
            "campaign_id": campaign_id,
            "metrics": metrics
        }
    
    def _track_apollo(self, config: Dict, campaign_id: str) -> List[Dict]:
        """Track responses using Apollo API"""
        
        api_key = config['api_key']
        
        # Note: Apollo's free tier may not have full email tracking
        # This is a placeholder structure
        
        self.log("Apollo response tracking not fully available - using simulated data")
        return self._generate_mock_responses(campaign_id)
    
    def _generate_mock_responses(self, campaign_id: str) -> List[Dict]:
        """Generate mock response data for demo"""
        
        # Simulate realistic engagement rates
        responses = []
        
        # Mock: 3 emails sent
        emails = [
            {"email": "john.smith@acmesaas.com", "lead": "John Smith"},
            {"email": "sarah.j@techflow.com", "lead": "Sarah Johnson"},
            {"email": "m.chen@datadrive.io", "lead": "Michael Chen"}
        ]
        
        for email_data in emails:
            # 60% open rate
            opened = random.random() < 0.6
            # 15% reply rate (if opened)
            replied = opened and random.random() < 0.25
            # 5% meeting booked (if replied)
            meeting_booked = replied and random.random() < 0.33
            
            response = {
                "campaign_id": campaign_id,
                "email": email_data['email'],
                "lead": email_data['lead'],
                "opened": opened,
                "opened_at": datetime.now().isoformat() if opened else None,
                "replied": replied,
                "replied_at": datetime.now().isoformat() if replied else None,
                "meeting_booked": meeting_booked,
                "reply_content": self._generate_mock_reply() if replied else None
            }
            
            responses.append(response)
        
        return responses
    
    def _generate_mock_reply(self) -> str:
        """Generate a mock reply"""
        replies = [
            "Thanks for reaching out. I'd be interested in learning more. Can we schedule a call next week?",
            "Interesting timing - we're actually evaluating solutions in this space. Let's talk.",
            "Not interested right now, but keep me posted on updates.",
        ]
        return random.choice(replies)
    
    def _calculate_metrics(self, responses: List[Dict]) -> Dict:
        """Calculate campaign metrics"""
        
        if not responses:
            return {
                "open_rate": 0,
                "reply_rate": 0,
                "meeting_rate": 0,
                "total_sent": 0
            }
        
        total = len(responses)
        opened = len([r for r in responses if r.get('opened')])
        replied = len([r for r in responses if r.get('replied')])
        meetings = len([r for r in responses if r.get('meeting_booked')])
        
        return {
            "total_sent": total,
            "total_opened": opened,
            "total_replied": replied,
            "total_meetings": meetings,
            "open_rate": round((opened / total * 100), 2) if total > 0 else 0,
            "reply_rate": round((replied / total * 100), 2) if total > 0 else 0,
            "meeting_rate": round((meetings / total * 100), 2) if total > 0 else 0
        }