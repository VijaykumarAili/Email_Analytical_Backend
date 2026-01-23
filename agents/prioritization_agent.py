from agents.base_agent import BaseAgent
from typing import Dict, Any
from config import get_settings

settings = get_settings()


class PrioritizationAgent(BaseAgent):
    """
    Agent responsible for prioritizing emails based on urgency and importance
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="PrioritizationAgent", temperature=0.3, **kwargs)
        self.priority_levels = settings.priority_levels
    
    def get_system_prompt(self) -> str:
        """Get system prompt for prioritization"""
        return """You are an expert email prioritization system for an insurance company.
Your task is to assign priority levels to customer emails: urgent, high, medium, or low.

Priority Guidelines:

URGENT (priority_score: 0.9-1.0):
- Claims with time-sensitive deadlines
- Critical complaints or escalations
- Policy cancellation/surrender requests
- Medical emergencies or death claims
- Regulatory compliance issues
- High-value customer issues

HIGH (priority_score: 0.7-0.89):
- Grievances and complaints
- Premium payment issues near due date
- Policy revival requests
- Service failures
- Important document requests

MEDIUM (priority_score: 0.4-0.69):
- General service requests
- Address changes
- Policy inquiries
- Premium payment questions
- Document submissions

LOW (priority_score: 0.0-0.39):
- General information requests
- Marketing inquiries
- Non-urgent policy questions
- Thank you messages
- Acknowledgments

Consider these factors:
1. Time sensitivity and deadlines
2. Financial impact
3. Customer sentiment (anger, frustration, urgency)
4. Regulatory or legal implications
5. Type of request (claims > complaints > inquiries)
6. Keywords indicating urgency (urgent, immediate, ASAP, deadline, etc.)"""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prioritize email
        
        Args:
            input_data: Dictionary with email data and classification
            
        Returns:
            Dictionary with priority, priority_score, and reasoning
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        category = input_data.get("category", "other")
        entities = input_data.get("entities", [])
        
        # Check for urgency keywords
        urgency_boost = self._check_urgency_keywords(subject, body)
        
        prompt = f"""Analyze this email and assign a priority level:

Subject: {subject}

Body: {body}

Category: {category}

Extracted Entities: {len(entities)} entities found

Respond with ONLY a JSON object in this exact format:
{{
    "priority": "urgent|high|medium|low",
    "priority_score": 0.85,
    "reasoning": "brief explanation of priority assignment"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.3)
        
        # Apply urgency boost if keywords detected
        if urgency_boost > 0:
            original_score = result.get("priority_score", 0.5)
            result["priority_score"] = min(1.0, original_score + urgency_boost)
            
            # Update priority level if score increased significantly
            new_score = result["priority_score"]
            if new_score >= 0.9:
                result["priority"] = "urgent"
            elif new_score >= 0.7:
                result["priority"] = "high"
            elif new_score >= 0.4:
                result["priority"] = "medium"
            else:
                result["priority"] = "low"
        
        # Validate priority
        priority = result.get("priority", "medium")
        if priority not in self.priority_levels:
            priority = "medium"
            result["priority"] = priority
        
        # Ensure priority_score is between 0 and 1
        priority_score = result.get("priority_score", 0.5)
        result["priority_score"] = max(0.0, min(1.0, priority_score))
        
        return result
    
    def _check_urgency_keywords(self, subject: str, body: str) -> float:
        """
        Check for urgency keywords and return boost score
        
        Args:
            subject: Email subject
            body: Email body
            
        Returns:
            Urgency boost score (0.0 to 0.2)
        """
        text = f"{subject} {body}".lower()
        
        # High urgency keywords
        high_urgency_keywords = [
            "urgent", "asap", "immediately", "emergency", "critical",
            "escalate", "deadline", "time-sensitive", "priority",
            "complaint", "grievance", "dissatisfied", "unacceptable"
        ]
        
        # Medium urgency keywords
        medium_urgency_keywords = [
            "important", "please help", "need assistance", "waiting",
            "delayed", "problem", "issue", "concern"
        ]
        
        boost = 0.0
        
        # Check high urgency keywords
        for keyword in high_urgency_keywords:
            if keyword in text:
                boost = max(boost, 0.15)
        
        # Check medium urgency keywords
        for keyword in medium_urgency_keywords:
            if keyword in text:
                boost = max(boost, 0.08)
        
        return boost