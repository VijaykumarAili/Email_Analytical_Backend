from agents.base_agent import BaseAgent
from typing import Dict, Any
from config import get_settings
import json

settings = get_settings()

class RoutingAgent(BaseAgent):
    """
    Agent responsible for routing emails to specific internal departments
    based on classification, priority, and content analysis.
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="RoutingAgent", temperature=0.1, **kwargs)
        self.department_map = settings.department_map

    def get_system_prompt(self) -> str:
        
        departments_str = ", ".join(settings.departments)
        
        return f"""You are an intelligent email routing system for an insurance company.
Your goal is to route emails to the correct internal department based on the category, priority, and content.

Available Departments: {departments_str}

Routing Guidelines:
1. 'complaint' with 'urgent' priority -> 'Escalation Desk'
2. 'claim_request' -> 'Claims Department'
3. 'premium_payment', 'surrender', 'policy_revival' -> 'Business Department'
4. 'address_change', 'general_inquiry', 'service_request' -> 'Customer Service'
5. Legal threats or fraud -> 'Legal & Compliance'
6. Technical website/app issues -> 'IT Support'

Output Requirement:
Return a JSON object with 'department', 'team_id', and 'routing_reason'."""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine routing destination
        
        Args:
            input_data: Dict containing category, priority, subject, body
            
        Returns:
            Dict with department and routing details
        """
        category = input_data.get("category", "other")
        priority = input_data.get("priority", "medium")
        body = input_data.get("body", "")
        subject = input_data.get("subject", "")
        
        
        if priority == "urgent" and category == "complaint":
            return {
                "department": "Escalation Desk",
                "team_id": "ESC_URGENT_01",
                "routing_reason": "Urgent Priority Complaint override",
                "confidence": 1.0
            }

        
        if category in self.department_map:
            dept = self.department_map[category]
            return {
                "department": dept,
                "team_id": self._get_default_team_id(dept),
                "routing_reason": f"Mapped from category: {category}",
                "confidence": 0.95
            }

        
        prompt = f"""Route this email:
Category: {category}
Priority: {priority}
Subject: {subject}
Body: {body}

Respond with ONLY a JSON object in this exact format:
{{
    "department": "Department Name",
    "team_id": "TEAM_CODE",
    "routing_reason": "Brief explanation",
    "confidence": 0.85
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.1)
        
        
        if result.get("department") not in settings.departments:
            
            result["department"] = "Customer Service"
            result["team_id"] = "GEN_QUEUE"
            
        return result

    def _get_default_team_id(self, department: str) -> str:
        """Helper to map department names to default internal IDs"""
        codes = {
            "Business Department": "BUS_FIN_01",
            "Claims Department": "CLM_OPS_01",
            "Customer Service": "CS_GEN_01",
            "Customer Experience Team": "CS_EXP_01",
            "IT Support": "IT_OPS_01",
            "Legal & Compliance": "LEG_COMP_01"
        }
        return codes.get(department, "GEN_QUEUE")