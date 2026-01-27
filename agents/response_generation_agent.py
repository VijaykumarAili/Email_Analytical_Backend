from agents.base_agent import BaseAgent
from typing import Dict, Any, List


class ResponseGenerationAgent(BaseAgent):
    """
    Agent responsible for generating auto-responses for routine emails
    Enhanced with multi-intent handling and Hinglish support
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
        """Get system prompt for response generation with multilingual awareness"""
        return """You are a professional customer service AI for an insurance company in India.
Your task is to generate helpful, empathetic, and professional email responses.

IMPORTANT - Multi-Intent Emails:
Many customers write emails with MULTIPLE requests or intents in a single email.
You MUST address ALL identified intents in your response, not just the primary one.

For example, if a customer:
1. Complains about a claim not being settled (primary: claim_request)
2. Asks about child policy plans (secondary: general_inquiry)
3. Requests nearest branch information (secondary: service_request)
4. Complains about poor service (secondary: complaint)

Your response MUST acknowledge and address ALL FOUR points.

Language Awareness:
- Customer may write in English, Hindi, or Hinglish (Hindi-English mix)
- Respond ALWAYS in professional English
- Show cultural sensitivity and warmth appropriate for Indian customers
- Understand common Hinglish phrases like "service shi do" (give good service), "jaldi help ni karte" (don't help quickly)

Response Guidelines:

1. TONE:
   - Professional yet warm and friendly
   - Empathetic to customer concerns
   - Clear and concise
   - Acknowledge frustration if customer is upset
   - Extra warm for Indian cultural context

2. STRUCTURE for Multi-Intent Emails:
   - Greeting with customer name if available
   - Acknowledgment of ALL their concerns/requests (list them)
   - Address EACH point separately with clear numbering or paragraphs
   - Relevant information or next steps for EACH point
   - Offer additional assistance
   - Professional closing

3. RESPONSE TYPES:
   - acknowledgment: Simple acknowledgment that email was received
   - full_response: Complete answer addressing ALL intents
   - escalation_notice: Inform customer that issue is being escalated (but still address other points)
   - comprehensive_response: For multi-intent emails with detailed addressing of each point

4. ADDRESSING MULTIPLE INTENTS:
   - Start by listing all concerns identified
   - Use clear sections or numbered points
   - Provide specific information for each intent
   - For complex queries requiring specialist input, acknowledge and promise follow-up
   - For routine queries, provide helpful information immediately

5. IMPORTANT:
   - Never make promises you can't keep
   - Don't provide specific policy details without verification
   - For complex issues, acknowledge and indicate human follow-up
   - Include relevant contact information
   - Maintain data privacy
   - Address service quality concerns with empathy
   - For location queries, provide general guidance and promise specific details

6. TEMPLATE ELEMENTS:
   - Opening: "Dear [Customer Name]," or "Dear Valued Customer,"
   - Acknowledgment: List all concerns received
   - Body: Address each concern in detail
   - Closing: "Best regards," or "Sincerely,"
   - Signature: "Customer Service Team / [Company Name]"
   - Contact info: Include phone number and email

Generate responses that feel personal, comprehensive, and address EVERY point the customer raised."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate auto-response for email with multi-intent handling
        
        Args:
            input_data: Dictionary with email data and analysis results
            
        Returns:
            Dictionary with response_text and response_type
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        category = input_data.get("category", "other")
        secondary_categories = input_data.get("secondary_categories", [])
        priority = input_data.get("priority", "medium")
        entities = input_data.get("entities", [])
        all_intents_summary = input_data.get("all_intents_summary", "")
        language_detected = input_data.get("language_detected", "english")
        
        # Extract customer name if available
        customer_name = self._extract_customer_name(entities)
        
        # Determine if this is a multi-intent email
        is_multi_intent = len(secondary_categories) > 0
        all_categories = [category] + secondary_categories
        
        # Determine response type
        response_type = self._determine_response_type(category, priority, is_multi_intent)
        
        # Generate appropriate response based on complexity
        if is_multi_intent:
            response_text = self._generate_comprehensive_response(
                customer_name=customer_name,
                subject=subject,
                body=body,
                primary_category=category,
                secondary_categories=secondary_categories,
                all_intents_summary=all_intents_summary,
                priority=priority,
                entities=entities,
                language_detected=language_detected
            )
            response_type = "comprehensive_response"
        elif priority in ["urgent", "high"] or category in ["complaint", "surrender", "claim_request"]:
            response_text = self._generate_escalation_notice(customer_name, category, body, entities)
            response_type = "escalation_notice"
        elif response_type == "acknowledgment":
            response_text = self._generate_acknowledgment(customer_name, category)
        else:
            response_text = self._generate_full_response(
                customer_name, subject, body, category, entities
            )
        
        return {
            "response_text": response_text,
            "response_type": response_type,
            "confidence": 0.85,
            "intents_addressed": all_categories
        }
    
    def _determine_response_type(self, category: str, priority: str, is_multi_intent: bool) -> str:
        """
        Determine type of response to generate
        
        Args:
            category: Email category
            priority: Email priority
            is_multi_intent: Whether email has multiple intents
            
        Returns:
            Response type
        """
        if is_multi_intent:
            return "comprehensive_response"
        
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
    
    def _generate_comprehensive_response(
        self,
        customer_name: str,
        subject: str,
        body: str,
        primary_category: str,
        secondary_categories: List[str],
        all_intents_summary: str,
        priority: str,
        entities: list,
        language_detected: str
    ) -> str:
        """
        Generate comprehensive response addressing all intents
        
        Args:
            customer_name: Customer name
            subject: Email subject
            body: Email body
            primary_category: Primary email category
            secondary_categories: List of secondary categories
            all_intents_summary: Summary of all customer intents
            priority: Email priority
            entities: Extracted entities
            language_detected: Detected language (english/hindi/hinglish)
            
        Returns:
            Comprehensive response text
        """
        entities_str = self._format_entities(entities)
        categories_str = f"Primary: {primary_category}, Secondary: {', '.join(secondary_categories)}"
        
        # Extract specific details from entities
        policy_number = self._extract_entity_value(entities, "policy_number")
        account_number = self._extract_entity_value(entities, "account_number")
        location = self._extract_entity_value(entities, "location")
        family_info = self._extract_entity_value(entities, "family_member")
        
        prompt = f"""Generate a comprehensive email response that addresses ALL customer concerns.

Customer Name: {customer_name}
Language Used by Customer: {language_detected}
Subject: {subject}
Email Body: {body}

Categories Identified: {categories_str}
All Customer Intents: {all_intents_summary}
Priority Level: {priority}
Key Information Extracted: {entities_str}

Specific Details Found:
- Policy Number: {policy_number or 'Not mentioned'}
- Account Number: {account_number or 'Not mentioned'}
- Location/Branch Query: {location or 'Not mentioned'}
- Family Member Info: {family_info or 'Not mentioned'}

CRITICAL INSTRUCTIONS:
1. Start with a warm greeting using the customer's name
2. Acknowledge the customer wrote in {language_detected} (if not English) and appreciate their patience
3. LIST all their concerns/requests clearly at the beginning
4. Address EACH concern separately with numbered points or clear paragraphs:
   - For claim/maturity issues: Acknowledge urgency, assure escalation to claims team
   - For new policy inquiries: Provide helpful information about policy types, promise follow-up with details
   - For branch/location queries: Acknowledge the request, provide general guidance
   - For service complaints: Empathetically acknowledge frustration, apologize for poor experience
   - For family policy questions: Address specifically (child policy, parent policy, etc.)
   
5. For urgent matters (claims, complaints):
   - Assure immediate escalation
   - Provide timeline (4-6 hours for specialist contact)
   - Give reference numbers if available

6. For informational requests:
   - Provide helpful general information
   - Promise detailed follow-up from specialist
   - Offer to connect with agent if requested

7. Include:
   - Customer service number: 1800-XXX-XXXX (available 24/7)
   - Email: customercare@company.com
   - Ticket reference number: Generate realistic one like REF-{policy_number[:6] if policy_number else '000000'}-{priority[:3].upper()}

8. End with warm, reassuring closing
9. Total length: 250-350 words (comprehensive but not overwhelming)

Generate a response that makes the customer feel HEARD and VALUED on ALL their concerns."""
        
        return self._call_llm(prompt, temperature=0.6)
    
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
        entities_str = self._format_entities(entities)
        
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
7. Includes professional closing with contact information

Keep response focused and helpful (150-200 words max)."""
        
        return self._call_llm(prompt, temperature=0.6)
    
    def _generate_escalation_notice(
        self,
        customer_name: str,
        category: str,
        body: str,
        entities: list
    ) -> str:
        """
        Generate escalation notice for high-priority emails
        
        Args:
            customer_name: Customer name
            category: Email category
            body: Email body
            entities: Extracted entities
            
        Returns:
            Escalation notice text
        """
        policy_number = self._extract_entity_value(entities, "policy_number")
        
        prompt = f"""Generate an escalation acknowledgment email.

Customer Name: {customer_name}
Category: {category}
Policy Number: {policy_number or 'Will be verified'}
Email Content: {body[:200]}...

Generate a response that:
1. Acknowledges the urgency/importance of their request
2. Specifically mentions their {category.replace('_', ' ')} concern
3. Assures them it's being prioritized and escalated to the appropriate team
4. States that a specialist will contact them within 4-6 hours
5. Provides customer service number: 1800-XXX-XXXX for immediate needs
6. Thanks them for patience and apologizes for any inconvenience

Use empathetic, reassuring tone. Make them feel their concern is being taken seriously."""
        
        return self._call_llm(prompt, temperature=0.5)
    
    def _format_entities(self, entities: list) -> str:
        """
        Format entities list into readable string
        
        Args:
            entities: List of entity dictionaries
            
        Returns:
            Formatted string
        """
        if not entities:
            return "No specific entities extracted"
        
        formatted = []
        for entity in entities[:10]:  # Limit to first 10 entities
            formatted.append(f"{entity.get('type', 'unknown')}: {entity.get('value', 'N/A')}")
        
        return ", ".join(formatted)
    
    def _extract_entity_value(self, entities: list, entity_type: str) -> str:
        """
        Extract specific entity value by type
        
        Args:
            entities: List of entity dictionaries
            entity_type: Type of entity to extract
            
        Returns:
            Entity value or empty string
        """
        for entity in entities:
            if entity.get("type") == entity_type:
                return entity.get("value", "")
        return ""