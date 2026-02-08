from typing import Dict, Any, List
import re

class ClaimsRouter:
    """Route claims based on extracted data and business rules"""
    
    def __init__(self, config):
        self.config = config
    
    def route_claim(self, extraction_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine routing for a claim based on business rules
        
        Returns:
            Dictionary with routing decision and reasoning
        """
        extracted_fields = extraction_result.get('extracted_fields', {})
        missing_fields = extraction_result.get('missing_fields', [])
        claim_type = extraction_result.get('claim_type', '')
        description = extracted_fields.get('description', '')
        estimate = extracted_fields.get('estimate_amount', 0)
        data_issues = extraction_result.get('data_issues', [])
        
        # Initialize routing decision
        route = "standard_processing"
        reasons = []
        flags = []
        
        # RULE 1: Missing mandatory fields → Manual review
        if missing_fields:
            route = "manual_review"
            reasons.append(f"Missing {len(missing_fields)} required field(s)")
            flags.append("incomplete_data")
        
        # RULE 2: Data quality issues → Quality check
        elif data_issues:
            route = "quality_review"
            reasons.append(f"Data quality issues detected")
            flags.append("data_quality")
        
        # RULE 3: Fast-track for small claims
        elif self._should_fast_track(extracted_fields):
            route = "fast_track"
            reasons.append(f"Estimate ${estimate:,.2f} below ${self.config.FAST_TRACK_THRESHOLD:,}")
            flags.append("low_value")
        
        # RULE 4: Fraud indicators → Investigation
        elif self._has_fraud_indicators(description):
            route = "fraud_investigation"
            reasons.append("Potential fraud indicators detected")
            flags.append("fraud_risk")
        
        # RULE 5: Injury claims → Specialist queue
        elif claim_type == "injury":
            route = "injury_specialist"
            reasons.append("Injury claim requires medical review")
            flags.append("injury")
        
        # RULE 6: High value claims → Senior adjuster
        elif self._is_high_value(estimate):
            route = "senior_adjuster"
            reasons.append(f"High value claim: ${estimate:,.2f}")
            flags.append("high_value")
        
        # RULE 7: Specific claim types → Specialized queues
        elif claim_type in ["theft", "fire", "weather"]:
            route = f"{claim_type}_specialist"
            reasons.append(f"{claim_type.capitalize()} claim requires specialized handling")
            flags.append(claim_type)
        
        # Prepare routing result
        routing_result = {
            "recommended_route": route,
            "reasoning": " | ".join(reasons),
            "flags": flags,
            "priority": self._calculate_priority(route, estimate),
            "estimated_processing_time": self._estimate_processing_time(route),
            "claim_type": claim_type,
            "estimated_damage": estimate,
            "has_injury": claim_type == "injury",
            "fraud_risk": self._has_fraud_indicators(description),
            "completeness_score": extraction_result.get('completion_percentage', 0)
        }
        
        return routing_result
    
    def _should_fast_track(self, data: Dict) -> bool:
        """Check if claim qualifies for fast-track"""
        estimate = data.get('estimate_amount', 0)
        try:
            estimate_amount = float(estimate) if estimate else 0
            return 0 < estimate_amount < self.config.FAST_TRACK_THRESHOLD
        except:
            return False
    
    def _has_fraud_indicators(self, description: str) -> bool:
        """Check for fraud indicators in description"""
        if not description:
            return False
        
        desc_lower = description.lower()
        
        # Check for fraud keywords
        for keyword in self.config.INVESTIGATION_KEYWORDS:
            if keyword in desc_lower:
                return True
        
        # Check for suspicious patterns
        suspicious_patterns = [
            r'no\s+witness',
            r'single\s+vehicle',
            r'lost\s+police\s+report',
            r'parking\s+lot.*hit.*run',
            r'new\s+policy.*accident',
            r'recently\s+purchased',
            r'financial\s+difficult',
            r'multiple\s*claims'
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, desc_lower, re.IGNORECASE):
                return True
        
        return False
    
    def _is_high_value(self, estimate) -> bool:
        """Check if claim is high value"""
        try:
            amount = float(estimate) if estimate else 0
            return amount >= 50000  # Claims over $50k go to senior adjuster
        except:
            return False
    
    def _calculate_priority(self, route: str, estimate: float) -> str:
        """Calculate claim priority"""
        if route in ["fraud_investigation", "injury_specialist"]:
            return "high"
        elif route == "fast_track":
            return "low"
        elif estimate > 10000:
            return "medium"
        else:
            return "normal"
    
    def _estimate_processing_time(self, route: str) -> str:
        """Estimate processing time based on route"""
        processing_times = {
            "fast_track": "1-2 days",
            "standard_processing": "3-5 days",
            "manual_review": "5-7 days",
            "quality_review": "4-6 days",
            "fraud_investigation": "7-14 days",
            "injury_specialist": "10-15 days",
            "senior_adjuster": "5-10 days",
            "theft_specialist": "7-12 days",
            "fire_specialist": "10-20 days",
            "weather_specialist": "7-14 days"
        }
        return processing_times.get(route, "5-7 days")
    
    def batch_route_claims(self, extraction_results: List[Dict]) -> List[Dict]:
        """Route multiple claims"""
        routing_decisions = []
        
        for result in extraction_results:
            if "error" not in result:
                routing = self.route_claim(result)
                routing_decisions.append({
                    **result,
                    "routing_decision": routing
                })
            else:
                routing_decisions.append({
                    **result,
                    "routing_decision": {
                        "recommended_route": "error_handling",
                        "reasoning": f"Processing error: {result.get('error', 'Unknown error')}",
                        "flags": ["processing_error"]
                    }
                })
        
        return routing_decisions