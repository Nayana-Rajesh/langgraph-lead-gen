"""
Outreach Content Agent - Generates personalized outreach messages
"""
from typing import Dict, Any, List
from agents import BaseAgent


class OutreachContentAgent(BaseAgent):
    """Agent for generating personalized outreach emails"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized outreach messages"""
        self.log("Generating outreach content...")
        
        ranked_leads = inputs.get('ranked_leads', [])
        persona = inputs.get('persona', 'SDR')
        tone = inputs.get('tone', 'friendly')
        
        if not ranked_leads:
            self.log("No leads to create outreach for", "warning")
            return {"messages": []}
        
        # Generate messages for top leads only (e.g., top 5 or score > 70)
        top_leads = [lead for lead in ranked_leads if lead.get('score', 0) > 60][:5]
        
        messages = []
        for lead in top_leads:
            try:
                message = self._generate_message(lead, persona, tone)
                messages.append({
                    "lead": lead.get('contact'),
                    "email": lead.get('email'),
                    "company": lead.get('company'),
                    "subject": message['subject'],
                    "email_body": message['body'],
                    "lead_score": lead.get('score')
                })
            except Exception as e:
                self.log(f"Error generating message for {lead.get('contact')}: {str(e)}", "error")
        
        self.log(f"Generated {len(messages)} personalized messages")
        return {"messages": messages}
    
    def _generate_message(self, lead: Dict, persona: str, tone: str) -> Dict:
        """Generate a personalized email message"""
        
        contact_name = lead.get('contact', 'there')
        company = lead.get('company', 'your company')
        role = lead.get('role', 'your role')
        technologies = lead.get('technologies', [])
        signal = lead.get('signal', '')
        
        # Create context for LLM
        context = f"""
        Lead Information:
        - Name: {contact_name}
        - Company: {company}
        - Role: {role}
        - Technologies: {', '.join(technologies) if technologies else 'Unknown'}
        - Signal: {signal}
        
        Persona: {persona} (Sales Development Representative)
        Tone: {tone}
        """
        
        prompt = f"""
        Write a personalized cold outreach email for this lead.
        
        {context}
        
        Requirements:
        - Keep it under 150 words
        - {tone} and professional tone
        - Mention their role and company
        - Reference a relevant pain point for their industry
        - Clear call-to-action (book a 15-min call)
        - No buzzwords or jargon
        - Subject line should be short and compelling
        
        Format:
        SUBJECT: [subject line]
        
        BODY:
        [email body]
        """
        
        response = self.get_llm_response(prompt)
        
        # Parse response
        parts = response.split('BODY:', 1)
        subject_line = "Quick question about sales automation"
        body = response
        
        if len(parts) == 2:
            subject_part = parts[0].replace('SUBJECT:', '').strip()
            body = parts[1].strip()
            if subject_part:
                subject_line = subject_part
        
        # Fallback to template if LLM fails
        if not body or len(body) < 50:
            return self._template_message(lead, tone)
        
        return {
            "subject": subject_line,
            "body": body
        }
    
    def _template_message(self, lead: Dict, tone: str) -> Dict:
        """Fallback template-based message"""
        
        contact_name = lead.get('contact', 'there').split()[0]  # First name
        company = lead.get('company', 'your company')
        
        subject = f"Quick question about {company}'s sales process"
        
        body = f"""Hi {contact_name},

I noticed {company} is growing and wanted to reach out.

Many sales teams we work with struggle with manual prospecting and follow-ups. We've helped companies like yours increase qualified leads by 40% through AI-powered automation.

Would you be open to a quick 15-minute call to explore how we could help {company}?

Best regards,
Alex Thompson
Analytos.ai
"""
        
        return {
            "subject": subject,
            "body": body
        }