"""
Prospect Search Agent - Searches for leads using Clay and Apollo APIs
"""
import requests
import json
from typing import Dict, Any, List
from agents import BaseAgent


class ProspectSearchAgent(BaseAgent):
    """Agent for searching prospects matching ICP criteria"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Search for prospects using Apollo API"""
        self.log("Starting prospect search...")
        
        icp = inputs.get('icp', {})
        signals = inputs.get('signals', [])
        
        # Get Apollo API credentials
        apollo_config = None
        for tool in self.tools:
            if tool['name'] == 'ApolloAPI':
                apollo_config = tool['config']
                break
        
        if not apollo_config or not apollo_config.get('api_key'):
            self.log("Apollo API key not found, using mock data", "warning")
            return self._get_mock_data(icp)
        
        try:
            # Search using Apollo API
            leads = self._search_apollo(apollo_config, icp, signals)
            
            self.log(f"Found {len(leads)} leads")
            return {"leads": leads}
            
        except Exception as e:
            self.log(f"Error searching prospects: {str(e)}", "error")
            # Return mock data as fallback
            return self._get_mock_data(icp)
    
    def _search_apollo(self, config: Dict, icp: Dict, signals: List[str]) -> List[Dict]:
        """Search using Apollo API"""
        api_key = config['api_key']
        endpoint = config.get('endpoint', 'https://api.apollo.io/v1/mixed_people_companies/search')
        
        headers = {
            'Content-Type': 'application/json',
            'Cache-Control': 'no-cache',
            'X-Api-Key': api_key
        }
        
        # Build search payload
        payload = {
            "api_key": api_key,
            "page": 1,
            "per_page": 10,
            "organization_locations": [icp.get('location', 'USA')],
            "organization_num_employees_ranges": [
                f"{icp.get('employee_count', {}).get('min', 100)},{icp.get('employee_count', {}).get('max', 1000)}"
            ],
            "person_titles": ["Sales Manager", "VP Sales", "Head of Sales", "Director of Sales"]
        }
        
        self.log(f"Querying Apollo API: {endpoint}")
        response = requests.post(endpoint, headers=headers, json=payload)
        
        if response.status_code != 200:
            self.log(f"Apollo API error: {response.status_code}", "error")
            raise Exception(f"Apollo API returned {response.status_code}")
        
        data = response.json()
        
        # Parse response
        leads = []
        for person in data.get('people', []):
            lead = {
                "company": person.get('organization', {}).get('name', 'Unknown'),
                "contact_name": person.get('name', 'Unknown'),
                "email": person.get('email', 'no-email@example.com'),
                "linkedin": person.get('linkedin_url', ''),
                "signal": signals[0] if signals else "prospect",
                "title": person.get('title', 'Unknown')
            }
            leads.append(lead)
        
        return leads
    
    def _get_mock_data(self, icp: Dict) -> Dict[str, Any]:
        """Return mock data for testing"""
        self.log("Using mock prospect data for testing")
        
        mock_leads = [
            {
                "company": "Acme SaaS Inc",
                "contact_name": "John Smith",
                "email": "john.smith@acmesaas.com",
                "linkedin": "https://linkedin.com/in/johnsmith",
                "signal": "recent_funding",
                "title": "VP of Sales"
            },
            {
                "company": "TechFlow Solutions",
                "contact_name": "Sarah Johnson",
                "email": "sarah.j@techflow.com",
                "linkedin": "https://linkedin.com/in/sarahjohnson",
                "signal": "hiring_for_sales",
                "title": "Head of Sales"
            },
            {
                "company": "DataDrive Corp",
                "contact_name": "Michael Chen",
                "email": "m.chen@datadrive.io",
                "linkedin": "https://linkedin.com/in/michaelchen",
                "signal": "recent_funding",
                "title": "Director of Business Development"
            }
        ]
        self.log(f"Found {len(mock_leads)} leads")
        return {"output":{"leads": mock_leads}}