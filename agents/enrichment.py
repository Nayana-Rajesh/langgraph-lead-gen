"""
Data Enrichment Agent - Enriches lead data with additional information
Uses Hunter.io (free tier) or LLM-based enrichment
"""
import requests
from typing import Dict, Any, List
from agents import BaseAgent

class DataEnrichmentAgent(BaseAgent):
    """Agent for enriching lead data using Hunter.io API or LLM"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich lead data with additional information"""
        self.log("Starting data enrichment...")
        
        leads = inputs.get('leads') or inputs.get('leads', [])
        
        if not leads:
            self.log("No leads to enrich", "warning")
            return {"enriched_leads": []}
        
        # Get Hunter.io config if available
        hunter_config = None
        for tool in self.tools:
            if tool['name'] == 'Hunter':
                hunter_config = tool['config']
                break
        
        enriched_leads = []
        
        for lead in leads:
            try:
                enriched = self._enrich_lead(lead, hunter_config)
                enriched_leads.append(enriched)
            except Exception as e:
                self.log(f"Error enriching lead {lead.get('contact_name')}: {str(e)}", "error")
                # Add lead with LLM-based enrichment
                enriched_leads.append(self._enrich_with_llm(lead))
        
        self.log(f"Enriched {len(enriched_leads)} leads")
        return {"enriched_leads": enriched_leads}
    
    def _enrich_lead(self, lead: Dict, hunter_config: Dict = None) -> Dict:
        """Enrich a single lead"""
        
        # If Hunter.io is available, use it
        if hunter_config and hunter_config.get('api_key'):
            return self._enrich_with_hunter(lead, hunter_config)
        
        # Otherwise use LLM-based enrichment (works without any API keys!)
        return self._enrich_with_llm(lead)
    
    def _enrich_with_hunter(self, lead: Dict, config: Dict) -> Dict:
        """Enrich using Hunter.io API (free tier: 25 requests/month)"""
        try:
            # Hunter.io Domain Search
            company = lead.get('company', '')
            domain = company.lower().replace(' ', '').replace('inc', '').replace('corp', '') + '.com'
            
            response = requests.get(
                f"https://api.hunter.io/v2/domain-search",
                params={
                    'domain': domain,
                    'api_key': config['api_key'],
                    'limit': 1
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                company_data = data.get('data', {})
                
                return {
                    "company": lead.get('company'),
                    "contact": lead.get('contact_name'),
                    "email": lead.get('email'),
                    "role": lead.get('title', 'Unknown'),
                    "technologies": self._extract_technologies(company_data),
                    "company_size": f"{company_data.get('employees', 'Unknown')} employees",
                    "linkedin": lead.get('linkedin', ''),
                    "company_industry": company_data.get('industry', 'Unknown')
                }
        except Exception as e:
            self.log(f"Hunter.io API error: {str(e)}", "warning")
        
        # Fallback to LLM
        return self._enrich_with_llm(lead)
    
    def _extract_technologies(self, company_data: Dict) -> List[str]:
        """Extract likely technologies from company data"""
        # Basic inference - in production, use BuiltWith or similar
        technologies = []
        industry = company_data.get('industry', '').lower()
        
        if 'saas' in industry or 'software' in industry:
            technologies = ['Salesforce', 'AWS', 'Slack', 'HubSpot']
        elif 'tech' in industry:
            technologies = ['AWS', 'Docker', 'Kubernetes', 'Python']
        else:
            technologies = ['Email Marketing', 'CRM', 'Analytics']
        
        return technologies
    
    def _enrich_with_llm(self, lead: Dict) -> Dict:
        """Enrich using LLM reasoning - works without any external APIs!"""
        
        prompt = f"""
        You are a B2B data enrichment expert. Based on the following lead information, 
        provide realistic enrichment data:
        
        Company: {lead.get('company')}
        Contact: {lead.get('contact_name')}
        Title: {lead.get('title', 'Unknown')}
        Industry Signal: {lead.get('signal', 'Unknown')}
        
        Provide enriched data in this exact format:
        Role: [Their full job title]
        Technologies: [4-5 comma-separated technologies they likely use]
        Company Size: [employee range like "100-500 employees"]
        Industry: [specific industry category]
        
        Be specific and realistic. Base your answer on the company name and title.
        """
        
        response = self.get_llm_response(prompt, context=lead)
        
        # Parse LLM response
        enriched_data = self._parse_llm_enrichment(response, lead)
        
        return enriched_data
    
    def _parse_llm_enrichment(self, llm_response: str, lead: Dict) -> Dict:
        """Parse LLM enrichment response"""
        
        lines = llm_response.split('\n')
        enriched = {
            "company": lead.get('company'),
            "contact": lead.get('contact_name'),
            "email": lead.get('email'),
            "role": lead.get('title', 'Sales Manager'),
            "technologies": [],
            "company_size": "100-500 employees",
            "linkedin": lead.get('linkedin', ''),
            "signal": lead.get('signal', ''),
            "industry": "Technology"
        }
        
        for line in lines:
            line = line.strip()
            if line.startswith('Role:'):
                enriched['role'] = line.replace('Role:', '').strip()
            elif line.startswith('Technologies:'):
                tech_str = line.replace('Technologies:', '').strip()
                enriched['technologies'] = [t.strip() for t in tech_str.split(',')]
            elif line.startswith('Company Size:'):
                enriched['company_size'] = line.replace('Company Size:', '').strip()
            elif line.startswith('Industry:'):
                enriched['industry'] = line.replace('Industry:', '').strip()
        
        # Ensure technologies is a list
        if not enriched['technologies']:
            enriched['technologies'] = self._get_default_technologies(lead)
        
        return enriched
    
    def _get_default_technologies(self, lead: Dict) -> List[str]:
        """Get default technologies based on company type"""
        company = lead.get('company', '').lower()
        
        if 'saas' in company or 'software' in company:
            return ['Salesforce', 'HubSpot', 'Slack', 'AWS', 'Intercom']
        elif 'data' in company or 'analytics' in company:
            return ['Python', 'Tableau', 'Snowflake', 'AWS', 'SQL']
        elif 'tech' in company:
            return ['AWS', 'Docker', 'Kubernetes', 'PostgreSQL', 'React']
        else:
            return ['Salesforce', 'HubSpot', 'Google Workspace', 'Slack']