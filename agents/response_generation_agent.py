from agents.base_agent import BaseAgent
from typing import Dict, Any


class ResponseGenerationAgent(BaseAgent):
    """
    Agent responsible for generating auto-responses for routine emails
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="ResponseGenerationAgent", temperature=0.5, **kwargs)
        
        # Categories that should get auto-responses
        self.auto_response_categories = [
            "general_inquiry",
            "address_change",
            "premium_payment",
            "service_request"
        ]
    
    def get_system_prompt(self) -> str:
        """Get system prompt for response generation"""
        return """You are a professional customer service AI for an insurance company.
Your task is to generate helpful, empathetic, and professional email responses.

Response Guidelines:

1. TONE:
   - Professional yet warm and friendly
   - Empathetic to customer concerns
   - Clear and concise
   - Avoid jargon when possible

2. STRUCTURE:
   - Greeting with customer name if available
   - Acknowledgment of their request/concern
   - Relevant information or next steps
   - Offer additional assistance
   - Professional closing

3. RESPONSE TYPES:
   - acknowledgment: Simple acknowledgment that email was received
   - full_response: Complete answer to routine queries
   - escalation_notice: Inform customer that issue is being escalated

4. IMPORTANT:
   - Never make promises you can't keep
   - Don't provide specific policy details without verification
   - For complex issues, acknowledge and indicate human follow-up
   - Include relevant contact information
   - Maintain data privacy

5. TEMPLATE ELEMENTS:
   - Opening: "Dear [Customer Name]," or "Dear Valued Customer,"
   - Body: Address their specific concern
   - Closing: "Best regards," or "Sincerely,"
   - Signature: "Customer Service Team / [Company Name]"

Generate responses that feel personal, not automated."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate auto-response for email
        
        Args:
            input_data: Dictionary with email data and analysis results
            
        Returns:
            Dictionary with response_text and response_type
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        category = input_data.get("category", "other")
        priority = input_data.get("priority", "medium")
        entities = input_data.get("entities", [])
        
        # Extract customer name if available
        customer_name = self._extract_customer_name(entities)
        
        # Determine response type
        response_type = self._determine_response_type(category, priority)
        
        # Don't generate responses for high-priority or sensitive categories
        if priority in ["urgent", "high"] or category in ["complaint", "surrender", "claim_request"]:
            return {
                "response_text": self._generate_escalation_notice(customer_name, category),
                "response_type": "escalation_notice",
                "confidence": 0.9
            }
        
        # Generate appropriate response
        if response_type == "acknowledgment":
            response_text = self._generate_acknowledgment(customer_name, category)
        else:
            response_text = self._generate_full_response(
                customer_name, subject, body, category, entities
            )
        
        return {
            "response_text": response_text,
            "response_type": response_type,
            "confidence": 0.85
        }
    
    def _determine_response_type(self, category: str, priority: str) -> str:
        """
        Determine type of response to generate
        
        Args:
            category: Email category
            priority: Email priority
            
        Returns:
            Response type
        """
        # High priority or sensitive categories get escalation notice
        if priority in ["urgent", "high"]:
            return "escalation_notice"
        
        # Routine categories get full response
        if category in self.auto_response_categories:
            return "full_response"
        
        # Default to acknowledgment
        return "acknowledgment"
    
    def _extract_customer_name(self, entities: list) -> str:
        """
        Extract customer name from entities
        
        Args:
            entities: List of extracted entities
            
        Returns:
            Customer name or default greeting
        """
        for entity in entities:
            if entity.get("type") == "customer_name":
                return entity.get("value", "Valued Customer")
        
        return "Valued Customer"
    
    def _generate_acknowledgment(self, customer_name: str, category: str) -> str:
        """
        Generate simple acknowledgment response
        
        Args:
            customer_name: Customer name
            category: Email category
            
        Returns:
            Acknowledgment text
        """
        prompt = f"""Generate a brief acknowledgment email for a customer.

Customer Name: {customer_name}
Category: {category}

Generate a professional acknowledgment that:
1. Thanks them for contacting us
2. Confirms we received their {category.replace('_', ' ')} request
3. States that we're reviewing it and will respond soon
4. Provides typical response timeframe (24-48 hours)

Keep it brief (3-4 sentences). Use professional but warm tone."""
        
        return self._call_llm(prompt, temperature=0.5)
    
    def _generate_full_response(
        self,
        customer_name: str,
        subject: str,
        body: str,
        category: str,
        entities: list
    ) -> str:
        """
        Generate complete response
        
        Args:
            customer_name: Customer name
            subject: Email subject
            body: Email body
            category: Email category
            entities: Extracted entities
            
        Returns:
            Full response text
        """
        entities_str = ", ".join([f"{e['type']}: {e['value']}" for e in entities[:5]])
        
        prompt = f"""Generate a helpful email response for this customer inquiry:

Customer Name: {customer_name}
Category: {category}
Subject: {subject}
Body: {body}
Key Information: {entities_str}

Generate a complete, professional response that:
1. Greets the customer by name
2. Acknowledges their specific request
3. Provides helpful information or next steps
4. For routine requests (address change, general inquiry), provide standard process
5. For queries requiring verification, politely state that we need to verify details
6. Offers additional assistance
7. Includes professional closing

Keep response focused and helpful (150-200 words max)."""
        
        return self._call_llm(prompt, temperature=0.6)
    
    def _generate_escalation_notice(self, customer_name: str, category: str) -> str:
        """
        Generate escalation notice for high-priority emails
        
        Args:
            customer_name: Customer name
            category: Email category
            
        Returns:
            Escalation notice text
        """
        prompt = f"""Generate an escalation acknowledgment email.

Customer Name: {customer_name}
Category: {category}

Generate a response that:
1. Acknowledges the urgency/importance of their request
2. Assures them it's being prioritized
3. States that a specialist will contact them within 4-6 hours
4. Provides emergency contact number if extremely urgent
5. Thanks them for patience

Use empathetic, reassuring tone."""
        
        return self._call_llm(prompt, temperature=0.5)