"""
Scoring Agent - Scores and ranks leads based on ICP fit
"""
from typing import Dict, Any, List
from agents import BaseAgent


class ScoringAgent(BaseAgent):
    """Agent for scoring and ranking leads"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Score leads based on ICP criteria"""
        self.log("Starting lead scoring...")
        
        enriched_leads = inputs.get('enriched_leads', [])
        scoring_criteria = inputs.get('scoring_criteria', {})
        
        if not enriched_leads:
            self.log("No leads to score", "warning")
            return {"ranked_leads": []}
        
        # Score each lead
        scored_leads = []
        for lead in enriched_leads:
            score = self._calculate_score(lead, scoring_criteria)
            lead['score'] = score
            scored_leads.append(lead)
        
        # Sort by score (highest first)
        ranked_leads = sorted(scored_leads, key=lambda x: x['score'], reverse=True)
        
        self.log(f"Scored and ranked {len(ranked_leads)} leads")
        
        # Log top 3 scores
        for i, lead in enumerate(ranked_leads[:3], 1):
            self.log(f"#{i}: {lead['contact']} at {lead['company']} - Score: {lead['score']:.2f}")
        
        return {"ranked_leads": ranked_leads}
    
    def _calculate_score(self, lead: Dict, criteria: Dict) -> float:
        """Calculate lead score based on multiple factors"""
        
        score = 0.0
        
        # Get weights (default to equal weighting)
        revenue_weight = criteria.get('revenue_weight', 0.3)
        employee_weight = criteria.get('employee_weight', 0.2)
        signal_weight = criteria.get('signal_weight', 0.5)
        
        # Score based on company size (mock logic)
        company_size = lead.get('company_size', '100-500 employees')
        if '100-500' in company_size:
            size_score = 0.8
        elif '500-1000' in company_size or '50-100' in company_size:
            size_score = 0.9
        else:
            size_score = 0.6
        
        score += size_score * employee_weight
        
        # Score based on technologies (more relevant tech = higher score)
        technologies = lead.get('technologies', [])
        relevant_tech = ['Salesforce', 'HubSpot', 'AWS', 'Slack']
        tech_matches = len([t for t in technologies if t in relevant_tech])
        tech_score = min(tech_matches / len(relevant_tech), 1.0)
        score += tech_score * revenue_weight
        
        # Score based on signal
        signal = lead.get('signal', '')
        if signal == 'recent_funding':
            signal_score = 1.0
        elif signal == 'hiring_for_sales':
            signal_score = 0.9
        else:
            signal_score = 0.5
        
        score += signal_score * signal_weight
        
        # Normalize to 0-100
        score = score * 100
        
        return round(score, 2)