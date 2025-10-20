"""
Feedback Trainer Agent - Analyzes performance and suggests improvements
"""
from typing import Dict, Any, List
from datetime import datetime
from agents import BaseAgent


class FeedbackTrainerAgent(BaseAgent):
    """Agent for analyzing campaign performance and suggesting improvements"""
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze responses and generate recommendations"""
        self.log("Starting feedback analysis...")
        
        responses = inputs.get('responses', [])
        
        if not responses:
            self.log("No responses to analyze", "warning")
            return {"recommendations": []}
        
        # Analyze performance
        metrics = self._extract_metrics(responses)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(metrics, responses)
        
        # Save to file (simulates Google Sheets)
        self._save_to_local_file(recommendations, metrics)
        
        self.log(f"Generated {len(recommendations)} recommendations")
        
        return {
            "recommendations": recommendations,
            "metrics": metrics,
            "status": "pending_approval",
            "message": "Recommendations saved for review"
        }
    
    def _extract_metrics(self, responses: List[Dict]) -> Dict:
        """Extract key metrics from responses"""
        
        total = len(responses)
        opened = len([r for r in responses if r.get('opened')])
        replied = len([r for r in responses if r.get('replied')])
        meetings = len([r for r in responses if r.get('meeting_booked')])
        
        return {
            "total_sent": total,
            "open_count": opened,
            "reply_count": replied,
            "meeting_count": meetings,
            "open_rate": round((opened / total * 100), 2) if total > 0 else 0,
            "reply_rate": round((replied / total * 100), 2) if total > 0 else 0,
            "meeting_rate": round((meetings / total * 100), 2) if total > 0 else 0
        }
    
    def _generate_recommendations(self, metrics: Dict, responses: List[Dict]) -> List[Dict]:
        """Generate improvement recommendations"""
        
        recommendations = []
        
        # Analyze open rate
        if metrics['open_rate'] < 40:
            recommendations.append({
                "category": "Subject Lines",
                "priority": "high",
                "current_metric": f"Open rate: {metrics['open_rate']}%",
                "issue": "Low open rate indicates subject lines may not be compelling",
                "suggestion": "Test shorter, more curiosity-driven subject lines",
                "expected_impact": "Increase open rate to 45-55%"
            })
        
        # Analyze reply rate
        if metrics['reply_rate'] < 10:
            recommendations.append({
                "category": "Email Content",
                "priority": "high",
                "current_metric": f"Reply rate: {metrics['reply_rate']}%",
                "issue": "Low reply rate suggests message may not resonate",
                "suggestion": "Shorten email to under 100 words, lead with pain point",
                "expected_impact": "Increase reply rate to 12-18%"
            })
        
        # Analyze ICP targeting
        if metrics['open_rate'] > 50 and metrics['reply_rate'] < 10:
            recommendations.append({
                "category": "ICP Targeting",
                "priority": "medium",
                "current_metric": f"Open rate: {metrics['open_rate']}%, Reply rate: {metrics['reply_rate']}%",
                "issue": "High opens but low replies suggests targeting may be too broad",
                "suggestion": "Refine ICP filters to focus on 200-500 employee companies",
                "expected_impact": "Improve reply quality and conversion rate"
            })
        
        # Use LLM for additional insights
        llm_recommendations = self._get_llm_insights(metrics)
        if llm_recommendations:
            recommendations.extend(llm_recommendations)
        
        return recommendations
    
    def _get_llm_insights(self, metrics: Dict) -> List[Dict]:
        """Use LLM to generate additional insights"""
        
        prompt = f"""
        Analyze this email campaign performance and suggest ONE specific improvement:
        
        Metrics:
        - Open Rate: {metrics['open_rate']}%
        - Reply Rate: {metrics['reply_rate']}%
        - Meeting Rate: {metrics['meeting_rate']}%
        
        Provide a specific, actionable recommendation in this format:
        Category: [Subject Lines / Email Content / ICP Targeting / Timing]
        Suggestion: [Specific change to make]
        Expected Impact: [What should improve]
        """
        
        try:
            response = self.get_llm_response(prompt)
            
            return [{
                "category": "AI Insight",
                "priority": "medium",
                "suggestion": response,
                "source": "LLM Analysis"
            }]
        except:
            return []
    
    def _save_to_local_file(self, recommendations: List[Dict], metrics: Dict):
        """Save to local file as fallback"""
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"recommendations_{timestamp}.txt"
            
            with open(filename, 'w') as f:
                f.write("=== CAMPAIGN PERFORMANCE ANALYSIS ===\n\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("METRICS:\n")
                for key, value in metrics.items():
                    f.write(f"  {key}: {value}\n")
                
                f.write("\n\nRECOMMENDATIONS:\n")
                f.write("=" * 60 + "\n\n")
                
                for i, rec in enumerate(recommendations, 1):
                    f.write(f"{i}. {rec.get('category', 'General')} [Priority: {rec.get('priority', 'medium')}]\n")
                    f.write(f"   Issue: {rec.get('issue', '')}\n")
                    f.write(f"   Suggestion: {rec.get('suggestion', '')}\n")
                    f.write(f"   Expected Impact: {rec.get('expected_impact', '')}\n\n")
                
                f.write("\nSTATUS: Pending human approval\n")
                f.write("Please review and approve changes before applying to workflow.\n")
            
            self.log(f"Recommendations saved to {filename}")
            
        except Exception as e:
            self.log(f"Error saving recommendations: {str(e)}", "error")