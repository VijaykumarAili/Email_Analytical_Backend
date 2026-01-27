from agents.base_agent import BaseAgent
from typing import Dict, Any
from config import get_settings
import json

settings = get_settings()


class ClassificationAgent(BaseAgent):
    """
    Agent responsible for classifying emails into predefined categories
    Enhanced with Hinglish (Hindi-English) language support
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="ClassificationAgent", temperature=0.3, **kwargs)
        self.categories = settings.email_categories
    
    def get_system_prompt(self) -> str:
        """Get system prompt for classification with multilingual support"""
        categories_str = ", ".join(self.categories)
        
        return f"""You are an expert email classification system for an insurance company in India.
You MUST be able to understand and process emails written in English, Hindi, or Hinglish (mix of Hindi and English).

Your task is to classify customer emails into one of these categories: {categories_str}.

Category Definitions:
- complaint: Customer complaints about service, delays, or issues (खराब सर्विस, देरी, शिकायत)
- service_request: General service inquiries or requests (सर्विस रिक्वेस्ट, सहायता)
- surrender: Policy surrender or cancellation requests (पॉलिसी बंद करना, सरेंडर)
- address_change: Requests to update contact information (पता बदलना, एड्रेस अपडेट)
- policy_revival: Requests to revive lapsed policies (पॉलिसी दोबारा शुरू करना)
- general_inquiry: General questions about policies or services (सामान्य प्रश्न, जानकारी)
- premium_payment: Questions or issues about premium payments (प्रीमियम भुगतान, पेमेंट)
- claim_request: Insurance claim submissions or inquiries (क्लेम, मैच्योरिटी, दावा)
- legal_threat: Emails containing legal threats or mentions of legal action (कानूनी कार्रवाई)
- other: Emails that don't fit the above categories

IMPORTANT - Multi-Intent Emails:
If an email contains MULTIPLE requests or intents (e.g., claim issue + new policy inquiry + complaint),
you MUST identify the PRIMARY intent (the most urgent or important one) as the main category,
and list ALL secondary intents in the "secondary_categories" field.

Hinglish Examples to understand:
- "service shi do yr" = "give good service" (complaint about service)
- "jaldi help ni karte" = "don't help quickly" (complaint)
- "mai papa ke liye bhi policy lunga" = "I will also take policy for my father" (general_inquiry/new policy)
- "agent ko mera no de do" = "give my number to agent" (service_request)
- "nearest branch" = asking for branch location (general_inquiry)

Guidelines:
1. The main intent of the email - what is the PRIMARY reason for writing
2. Key phrases and keywords in English, Hindi, or Hinglish
3. Urgency indicators
4. Customer sentiment (anger, frustration, urgency)
5. Multiple intents - identify all of them

Be accurate and consistent in your classification. Pay special attention to code-mixed language (Hinglish)."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify email into category with multi-intent detection
        
        Args:
            input_data: Dictionary with 'subject' and 'body' keys
            
        Returns:
            Dictionary with category, secondary_categories, confidence, and reasoning
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        
        prompt = f"""Analyze this email carefully. It may contain multiple requests or intents.

Subject: {subject}

Body: {body}

TASK:
1. Identify the PRIMARY category (the most important/urgent request)
2. Identify ALL secondary categories if the email has multiple intents
3. Provide confidence score for primary classification
4. Explain your reasoning

Respond with ONLY a JSON object in this exact format:
{{
    "category": "primary_category_name",
    "secondary_categories": ["category2", "category3"],
    "confidence": 0.85,
    "reasoning": "Brief explanation of classification including all identified intents",
    "language_detected": "english|hindi|hinglish",
    "all_intents_summary": "Brief summary of all customer requests in this email"
}}

Note: If there's only ONE intent, secondary_categories should be an empty array []."""
        
        result = self._call_llm_json(prompt, temperature=0.3)
        
        # Validate primary category
        category = result.get("category", "other")
        if category not in self.categories:
            category = "other"
            result["category"] = category
        
        # Validate secondary categories
        secondary = result.get("secondary_categories", [])
        if secondary:
            validated_secondary = [c for c in secondary if c in self.categories and c != category]
            result["secondary_categories"] = validated_secondary
        else:
            result["secondary_categories"] = []
        
        # Ensure confidence is between 0 and 1
        confidence = result.get("confidence", 0.5)
        result["confidence"] = max(0.0, min(1.0, confidence))
        
        # Add default values for new fields if not present
        if "language_detected" not in result:
            result["language_detected"] = "unknown"
        
        if "all_intents_summary" not in result:
            result["all_intents_summary"] = "Single intent detected"
        
        return result