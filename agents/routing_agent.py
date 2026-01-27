from agents.base_agent import BaseAgent
from typing import Dict, Any, List
from config import get_settings
import json

settings = get_settings()

class RoutingAgent(BaseAgent):
    """
    Agent responsible for routing emails to specific internal departments
    based on classification, priority, and content analysis.
    Enhanced with multi-intent email handling.
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="RoutingAgent", temperature=0.1, **kwargs)
        self.department_map = settings.department_map

    def get_system_prompt(self) -> str:
        
        departments_str = ", ".join(settings.departments)
        
        return f"""You are an intelligent email routing system for an insurance company in India.
Your goal is to route emails to the correct internal department based on the category, priority, and content.

Available Departments: {departments_str}

IMPORTANT - Multi-Intent Email Routing:
When an email has multiple intents (primary + secondary categories), you must:
1. Route to the PRIMARY department based on most urgent/important intent
2. Create CC/notification list for other relevant departments
3. Provide clear reasoning for primary routing and CC decisions

Routing Guidelines:
1. 'complaint' with 'urgent' priority -> 'Escalation Desk' (PRIMARY)
2. 'claim_request' -> 'Claims Department' (PRIMARY)
3. 'premium_payment', 'surrender', 'policy_revival' -> 'Business Department' (PRIMARY)
4. 'address_change', 'general_inquiry', 'service_request' -> 'Customer Service' (PRIMARY)
5. Legal threats or fraud -> 'Legal & Compliance' (PRIMARY)
6. Technical website/app issues -> 'IT Support' (PRIMARY)

Multi-Intent Routing Rules:
- If claim_request + general_inquiry -> PRIMARY: Claims, CC: Customer Service
- If complaint + service_request -> PRIMARY: Escalation Desk (if urgent) or Customer Service
- If claim_request + complaint -> PRIMARY: Claims (urgent handling), CC: Customer Experience Team
- Any complaint + other categories -> Consider complaint severity for routing

Priority Override Rules:
- URGENT + any complaint -> Route to Escalation Desk regardless of other categories
- Maturity claim not settled -> Route to Claims with URGENT flag

Output Requirement:
Return a JSON object with:
- 'department': Primary department
- 'cc_departments': List of departments to CC/notify
- 'team_id': Primary team ID
- 'routing_reason': Explanation of routing decision
- 'secondary_handling': Instructions for handling secondary intents"""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine routing destination with multi-intent awareness
        
        Args:
            input_data: Dict containing category, secondary_categories, priority, subject, body
            
        Returns:
            Dict with department, cc_departments, and routing details
        """
        category = input_data.get("category", "other")
        secondary_categories = input_data.get("secondary_categories", [])
        priority = input_data.get("priority", "medium")
        body = input_data.get("body", "")
        subject = input_data.get("subject", "")
        all_intents_summary = input_data.get("all_intents_summary", "")
        
        # Check if multi-intent email
        is_multi_intent = len(secondary_categories) > 0
        
        # Priority override: Urgent complaint goes to Escalation Desk
        if priority == "urgent" and (category == "complaint" or "complaint" in secondary_categories):
            return {
                "department": "Escalation Desk",
                "cc_departments": self._get_cc_departments(category, secondary_categories),
                "team_id": "ESC_URGENT_01",
                "routing_reason": "Urgent Priority Complaint override - escalation required",
                "confidence": 1.0,
                "is_multi_intent": is_multi_intent,
                "secondary_handling": self._get_secondary_handling_notes(secondary_categories)
            }

        # Direct mapping for primary category
        if category in self.department_map and not is_multi_intent:
            dept = self.department_map[category]
            return {
                "department": dept,
                "cc_departments": [],
                "team_id": self._get_default_team_id(dept),
                "routing_reason": f"Single intent - mapped from category: {category}",
                "confidence": 0.95,
                "is_multi_intent": False,
                "secondary_handling": ""
            }

        # Multi-intent routing using LLM
        if is_multi_intent:
            return self._route_multi_intent_email(
                category=category,
                secondary_categories=secondary_categories,
                priority=priority,
                subject=subject,
                body=body,
                all_intents_summary=all_intents_summary
            )

        # Fallback to LLM for unclear cases
        prompt = f"""Route this email:
Category: {category}
Priority: {priority}
Subject: {subject}
Body: {body}

Respond with ONLY a JSON object in this exact format:
{{
    "department": "Department Name",
    "cc_departments": [],
    "team_id": "TEAM_CODE",
    "routing_reason": "Brief explanation",
    "confidence": 0.85,
    "secondary_handling": ""
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.1)
        
        # Validate department
        if result.get("department") not in settings.departments:
            result["department"] = "Customer Service"
            result["team_id"] = "GEN_QUEUE"
        
        result["is_multi_intent"] = False
        return result

    def _route_multi_intent_email(
        self,
        category: str,
        secondary_categories: List[str],
        priority: str,
        subject: str,
        body: str,
        all_intents_summary: str
    ) -> Dict[str, Any]:
        """
        Route multi-intent email with intelligent department selection
        
        Args:
            category: Primary category
            secondary_categories: List of secondary categories
            priority: Email priority
            subject: Email subject
            body: Email body
            all_intents_summary: Summary of all intents
            
        Returns:
            Routing decision with CC departments
        """
        all_categories = [category] + secondary_categories
        categories_str = f"Primary: {category}, Secondary: {', '.join(secondary_categories)}"
        
        prompt = f"""Route this MULTI-INTENT email intelligently:

Primary Category: {category}
Secondary Categories: {secondary_categories}
Priority: {priority}
All Customer Intents: {all_intents_summary}

Subject: {subject}
Body: {body}

ROUTING INSTRUCTIONS:
1. Identify the PRIMARY department that should handle this email first
   - Consider urgency: Claims > Complaints > Service Requests > General Inquiries
   - Consider priority level
   
2. Identify ALL departments that should be CC'd or notified

3. Provide clear handling instructions for secondary intents

Examples:
- Claim not settled + new policy inquiry + branch location -> PRIMARY: Claims, CC: Customer Service
- Complaint + service request + branch query -> PRIMARY: Customer Experience Team, CC: Customer Service
- Maturity claim + child policy question -> PRIMARY: Claims, CC: Customer Service, Business Department

Respond with ONLY a JSON object:
{{
    "department": "Primary Department Name",
    "cc_departments": ["Department 2", "Department 3"],
    "team_id": "PRIMARY_TEAM_CODE",
    "routing_reason": "Detailed explanation of why this is the primary department and which secondary departments are CC'd",
    "confidence": 0.90,
    "secondary_handling": "Clear instructions on how each department should handle their part of the customer's request"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.1)
        
        # Validate primary department
        if result.get("department") not in settings.departments:
            result["department"] = self.department_map.get(category, "Customer Service")
            result["team_id"] = self._get_default_team_id(result["department"])
        
        # Validate CC departments
        cc_depts = result.get("cc_departments", [])
        validated_cc = [d for d in cc_depts if d in settings.departments and d != result["department"]]
        result["cc_departments"] = validated_cc
        
        result["is_multi_intent"] = True
        
        return result

    def _get_cc_departments(self, primary_category: str, secondary_categories: List[str]) -> List[str]:
        """
        Get CC departments based on categories
        
        Args:
            primary_category: Primary email category
            secondary_categories: List of secondary categories
            
        Returns:
            List of departments to CC
        """
        cc_depts = []
        
        for cat in secondary_categories:
            if cat in self.department_map:
                dept = self.department_map[cat]
                if dept not in cc_depts:
                    cc_depts.append(dept)
        
        return cc_depts

    def _get_secondary_handling_notes(self, secondary_categories: List[str]) -> str:
        """
        Generate handling notes for secondary intents
        
        Args:
            secondary_categories: List of secondary categories
            
        Returns:
            Handling instructions string
        """
        if not secondary_categories:
            return ""
        
        notes = []
        for cat in secondary_categories:
            if cat == "general_inquiry":
                notes.append("Customer Service should follow up on general inquiries")
            elif cat == "service_request":
                notes.append("Service request should be addressed by Customer Service team")
            elif cat == "complaint":
                notes.append("Customer Experience Team should monitor complaint resolution")
            elif cat in ["premium_payment", "policy_revival"]:
                notes.append("Business Department should handle policy-related questions")
        
        return "; ".join(notes)

    def _get_default_team_id(self, department: str) -> str:
        """Helper to map department names to default internal IDs"""
        codes = {
            "Business Department": "BUS_FIN_01",
            "Claims Department": "CLM_OPS_01",
            "Customer Service": "CS_GEN_01",
            "Customer Experience Team": "CS_EXP_01",
            "IT Support": "IT_OPS_01",
            "Legal & Compliance": "LEG_COMP_01",
            "Escalation Desk": "ESC_URGENT_01"
        }
        return codes.get(department, "GEN_QUEUE")