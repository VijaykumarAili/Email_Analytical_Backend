from agents.base_agent import BaseAgent
from typing import Dict, Any
from config import get_settings
import json

settings = get_settings()


class ClassificationAgent(BaseAgent):
    """
    Agent responsible for classifying emails into predefined categories
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="ClassificationAgent", temperature=0.3, **kwargs)
        self.categories = settings.email_categories
    
    def get_system_prompt(self) -> str:
        """Get system prompt for classification"""
        categories_str = ", ".join(self.categories)
        
        return f"""You are an expert email classification system for an insurance company.
Your task is to classify customer emails into one of these categories: {categories_str}.

Guidelines:
- complaint: Customer complaints about service, delays, or issues
- service_request: General service inquiries or requests
- surrender: Policy surrender or cancellation requests
- address_change: Requests to update contact information
- policy_revival: Requests to revive lapsed policies
- general_inquiry: General questions about policies or services
- premium_payment: Questions or issues about premium payments
- claim_request: Insurance claim submissions or inquiries
- legal_threat: Emails containing legal threats or mentions of legal action
- other: Emails that don't fit the above categories

Analyze the email subject and body carefully. Consider:
1. The main intent of the email
2. Key phrases and keywords
3. Urgency indicators
4. Customer sentiment

Be accurate and consistent in your classification."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify email into category
        
        Args:
            input_data: Dictionary with 'subject' and 'body' keys
            
        Returns:
            Dictionary with category, confidence, and reasoning
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        
        prompt = f"""Classify this email:

Subject: {subject}

Body: {body}

Respond with ONLY a JSON object in this exact format:
{{
    "category": "one of the predefined categories",
    "confidence": 0.95,
    "reasoning": "brief explanation of why this category was chosen"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.3)
        
        # Validate category
        category = result.get("category", "other")
        if category not in self.categories:
            category = "other"
            result["category"] = category
        
        # Ensure confidence is between 0 and 1
        confidence = result.get("confidence", 0.5)
        result["confidence"] = max(0.0, min(1.0, confidence))
        
        return result