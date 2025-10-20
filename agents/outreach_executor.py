"""
Outreach Executor Agent - Sends emails and tracks delivery
"""
import requests
from typing import Dict, Any, List
from datetime import datetime
import uuid
from agents import BaseAgent


class OutreachExecutorAgent(BaseAgent):
    """Agent for executing email outreach campaigns"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Send outreach emails"""
        self.log("Starting outreach execution...")
        
        messages = inputs.get('messages', [])
        
        if not messages:
            self.log("No messages to send", "warning")
            return {"sent_status": [], "campaign_id": None}
        
        # Generate campaign ID
        campaign_id = f"campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Get API config
        api_config = None
        for tool in self.tools:
            if tool['name'] == 'ApolloAPI':
                api_config = tool['config']
                break
        
        sent_status = []
        
        for message in messages:
            try:
                status = self._send_email(message, api_config, campaign_id)
                sent_status.append(status)
            except Exception as e:
                self.log(f"Error sending to {message.get('email')}: {str(e)}", "error")
                sent_status.append({
                    "email": message.get('email'),
                    "status": "failed",
                    "error": str(e),
                    "campaign_id": campaign_id
                })
        
        success_count = len([s for s in sent_status if s['status'] == 'sent'])
        self.log(f"Sent {success_count}/{len(messages)} emails successfully")
        
        return {
            "sent_status": sent_status,
            "campaign_id": campaign_id,
            "summary": {
                "total": len(messages),
                "sent": success_count,
                "failed": len(messages) - success_count
            }
        }
    
    def _send_email(self, message: Dict, api_config: Dict = None, campaign_id: str = None) -> Dict:
        """Send a single email"""
        
        email = message.get('email')
        subject = message.get('subject')
        body = message.get('email_body')
        
        # In production, you would use SendGrid or Apollo API
        # For now, we'll simulate sending
        
        if api_config and api_config.get('api_key'):
            # Try to send via Apollo (if they support it)
            # Note: Apollo might not have direct email sending in free tier
            return self._send_via_apollo(message, api_config, campaign_id)
        
        # Simulate email sending for demo
        self.log(f"Simulating email send to {email}")
        
        return {
            "email": email,
            "lead": message.get('lead'),
            "company": message.get('company'),
            "status": "sent",
            "campaign_id": campaign_id,
            "sent_at": datetime.now().isoformat(),
            "subject": subject,
            "simulation": True,
            "message": "Email sending simulated (no actual email sent in demo mode)"
        }
    
    def _send_via_apollo(self, message: Dict, config: Dict, campaign_id: str) -> Dict:
        """Send via Apollo API (if available)"""
        
        # Apollo doesn't typically have direct email sending in free tier
        # This is a placeholder for the structure
        
        self.log(f"Apollo email sending not available in free tier - simulating send")
        
        return {
            "email": message.get('email'),
            "lead": message.get('lead'),
            "status": "sent",
            "campaign_id": campaign_id,
            "sent_at": datetime.now().isoformat(),
            "simulation": True
        }
