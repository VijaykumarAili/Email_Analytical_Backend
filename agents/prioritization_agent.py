from agents.base_agent import BaseAgent
from typing import Dict, Any
from config import get_settings

settings = get_settings()


class PrioritizationAgent(BaseAgent):
    """
    Agent responsible for prioritizing emails based on urgency and importance
    Enhanced with Hinglish (Hindi-English) support
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="PrioritizationAgent", temperature=0.3, **kwargs)
        self.priority_levels = settings.priority_levels
    
    def get_system_prompt(self) -> str:
        """Get system prompt for prioritization with multilingual support"""
        return """You are an expert email prioritization system for an insurance company in India.
Your task is to assign priority levels to customer emails: urgent, high, medium, or low.

You MUST be able to understand and prioritize emails written in English, Hindi, or Hinglish (mix of Hindi and English).

Priority Guidelines:

URGENT (priority_score: 0.9-1.0):
- Claims with time-sensitive deadlines or maturity claims not settled
- Critical complaints or escalations
- Policy cancellation/surrender requests
- Medical emergencies or death claims
- Regulatory compliance issues
- High-value customer issues
- Multiple complaints in one email
- Legal threats or mention of consumer forum

HIGH (priority_score: 0.7-0.89):
- Grievances and complaints about poor service
- Premium payment issues near due date
- Policy revival requests
- Service failures
- Important document requests
- Call center not responding complaints

MEDIUM (priority_score: 0.4-0.69):
- General service requests
- Address changes
- Policy inquiries
- Premium payment questions
- Document submissions
- New policy inquiries
- Branch location queries

LOW (priority_score: 0.0-0.39):
- General information requests
- Marketing inquiries
- Non-urgent policy questions
- Thank you messages
- Acknowledgments

Consider these factors:
1. Time sensitivity and deadlines (maturity claim pending = URGENT)
2. Financial impact (money stuck = HIGH/URGENT)
3. Customer sentiment - anger, frustration, urgency
4. Regulatory or legal implications
5. Type of request (claims > complaints > inquiries)
6. Multiple issues in one email (increases priority)
7. Service quality complaints combined with other issues

Hinglish Urgency Indicators:
- "jaldi" (quickly, urgent)
- "abhi" (now, immediately)
- "bahut time ho gaya" (a lot of time has passed)
- "service shi nahi" or "service kharab" (bad service)
- "help nahi karte" (don't help)
- "call nahi uthate" (don't pick calls)
- "problem ho rahi hai" (having problem)
- Frustration words: "yr" (yaar = friend, but shows casual frustration)

Keywords indicating urgency (English/Hindi/Hinglish):
- urgent, ASAP, immediate, emergency, critical
- escalate, deadline, time-sensitive, priority
- complaint, grievance, dissatisfied, unacceptable
- maturity claim, settlement pending
- jaldi, abhi, turant (immediately)
- shi nahi (not good), kharab (bad)"""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prioritize email with enhanced multilingual support
        
        Args:
            input_data: Dictionary with email data and classification
            
        Returns:
            Dictionary with priority, priority_score, and reasoning
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        category = input_data.get("category", "other")
        secondary_categories = input_data.get("secondary_categories", [])
        entities = input_data.get("entities", [])
        language_detected = input_data.get("language_detected", "english")
        
        # Check for urgency keywords (including Hinglish)
        urgency_boost = self._check_urgency_keywords(subject, body)
        
        # Multi-intent emails should have higher priority
        is_multi_intent = len(secondary_categories) > 0
        multi_intent_boost = 0.1 if is_multi_intent else 0.0
        
        prompt = f"""Analyze this email and assign a priority level. Consider ALL aspects including language and sentiment.

Subject: {subject}

Body: {body}

Category: {category}
Secondary Categories: {secondary_categories if secondary_categories else 'None'}
Language Detected: {language_detected}
Extracted Entities: {len(entities)} entities found
Is Multi-Intent Email: {is_multi_intent}

IMPORTANT CONSIDERATIONS:
1. Maturity claims not settled = URGENT
2. Service complaints + other issues = Higher priority
3. Multiple intents in one email = Higher priority
4. Hinglish frustration indicators (jaldi, service shi nahi, etc.) = Higher priority
5. Call center not responding = HIGH priority
6. Customer asking for multiple things = Show they're in distress

Respond with ONLY a JSON object in this exact format:
{{
    "priority": "urgent|high|medium|low",
    "priority_score": 0.85,
    "reasoning": "brief explanation considering all factors including language, sentiment, and multiple intents"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.3)
        
        # Apply urgency boost if keywords detected
        if urgency_boost > 0:
            original_score = result.get("priority_score", 0.5)
            result["priority_score"] = min(1.0, original_score + urgency_boost)
        
        # Apply multi-intent boost
        if multi_intent_boost > 0:
            result["priority_score"] = min(1.0, result.get("priority_score", 0.5) + multi_intent_boost)
            
        # Update priority level based on adjusted score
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
        Check for urgency keywords (including Hinglish) and return boost score
        
        Args:
            subject: Email subject
            body: Email body
            
        Returns:
            Urgency boost score (0.0 to 0.25)
        """
        text = f"{subject} {body}".lower()
        
        # High urgency keywords (English)
        high_urgency_keywords = [
            "urgent", "asap", "immediately", "emergency", "critical",
            "escalate", "deadline", "time-sensitive", "priority",
            "complaint", "grievance", "dissatisfied", "unacceptable",
            "maturity claim", "not settled", "pending", "stuck",
            "legal action", "consumer forum", "ombudsman"
        ]
        
        # High urgency keywords (Hinglish)
        hinglish_urgency = [
            "jaldi", "abhi", "turant", "urgent hai",
            "service shi nahi", "service kharab", "service shi do",
            "help nahi karte", "help ni karte",
            "call nahi uthate", "call ni uthate",
            "bahut time ho gaya", "bahut der",
            "problem ho rahi", "dikkat hai",
            "pareshan", "naraz"
        ]
        
        # Medium urgency keywords
        medium_urgency_keywords = [
            "important", "please help", "need assistance", "waiting",
            "delayed", "problem", "issue", "concern",
            "not responding", "no response", "disappointed"
        ]
        
        boost = 0.0
        
        # Check high urgency keywords (English)
        for keyword in high_urgency_keywords:
            if keyword in text:
                boost = max(boost, 0.2)
        
        # Check Hinglish urgency keywords (even higher boost due to cultural context)
        for keyword in hinglish_urgency:
            if keyword in text:
                boost = max(boost, 0.25)
        
        # Check medium urgency keywords
        for keyword in medium_urgency_keywords:
            if keyword in text:
                boost = max(boost, 0.1)
        
        return boost