from agents.base_agent import BaseAgent
from typing import Dict, Any, List
from config import get_settings
import re

settings = get_settings()


class EntityExtractionAgent(BaseAgent):
    """
    Agent responsible for extracting key entities from emails
    Enhanced with Hinglish (Hindi-English) support
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="EntityExtractionAgent", temperature=0.2, **kwargs)
        self.entity_types = settings.entity_types
    
    def get_system_prompt(self) -> str:
        """Get system prompt for entity extraction with multilingual support"""
        entity_types_str = ", ".join(self.entity_types)
        
        return f"""You are an expert information extraction system for insurance emails in India.
You MUST be able to extract entities from emails written in English, Hindi, or Hinglish (mix of Hindi and English).

Entity types to extract: {entity_types_str}

Guidelines for each entity type:
- policy_number: Insurance policy numbers (often alphanumeric, e.g., POL123456, 98765432, 125678234)
- customer_name: Customer's full name (in any language/script)
- email: Email addresses
- phone_number: Phone numbers in any format (including Indian formats like 9876543210)
- date: Any dates mentioned (format as YYYY-MM-DD if possible)
- amount: Monetary amounts (extract number and currency, including Rs, ₹, INR)
- account_number: Bank account numbers (e.g., 24489dy2488)
- location: City names, branch locations, addresses (e.g., "Jaipur", "Malviya Nagar", "Transport Nagar")
- family_member: References to family members (e.g., "daughter", "papa", "1 year old daughter")
- child_age: Age of child if mentioned for child policies

IMPORTANT for Hinglish:
- "papa" = father
- "daughter" references should be extracted as family_member
- Location names may be in English or transliterated Hindi
- Numbers may be written in digits or words (including Hindi)

For each entity found:
1. Extract the exact value
2. Note the surrounding context
3. Assign a confidence score (0.0 to 1.0)
4. Identify the language/script used

Be thorough but precise. Extract entities even from code-mixed (Hinglish) text."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from email with enhanced multilingual support
        
        Args:
            input_data: Dictionary with 'subject' and 'body' keys
            
        Returns:
            Dictionary with extracted entities and reasoning
        """
        subject = input_data.get("subject", "")
        body = input_data.get("body", "")
        
        # First, try pattern-based extraction for high-confidence matches
        pattern_entities = self._pattern_based_extraction(subject, body)
        
        # Then use LLM for comprehensive extraction
        prompt = f"""Extract ALL relevant entities from this email. Pay special attention to multi-lingual content.

Subject: {subject}

Body: {body}

Look for:
- Policy numbers
- Customer names
- Contact information (email, phone)
- Bank account numbers
- Locations (cities, branch names, addresses)
- Family member references
- Ages (especially for children)
- Any dates
- Any amounts/money

Respond with ONLY a JSON object in this exact format:
{{
    "entities": [
        {{
            "type": "entity_type",
            "value": "extracted value",
            "confidence": 0.95,
            "context": "surrounding text that contains this entity",
            "language": "english|hindi|hinglish"
        }}
    ],
    "reasoning": "brief explanation of extraction approach and any challenges with multilingual content"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.2)
        
        # Merge pattern-based and LLM-based entities
        llm_entities = result.get("entities", [])
        merged_entities = self._merge_entities(pattern_entities, llm_entities)
        
        result["entities"] = merged_entities
        
        return result
    
    def _pattern_based_extraction(self, subject: str, body: str) -> List[Dict[str, Any]]:
        """
        Extract entities using regex patterns with enhanced support for Indian formats
        
        Args:
            subject: Email subject
            body: Email body
            
        Returns:
            List of extracted entities
        """
        text = f"{subject} {body}"
        entities = []
        
        # Policy number patterns (more flexible)
        policy_patterns = [
            r'\b[A-Z]{2,4}\d{6,10}\b',  # e.g., POL123456
            r'\b\d{8,12}\b',  # e.g., 125678234
            r'\bpolicy\s*(?:no|number|num)?[\s:]*(\d{6,12})\b'  # "policy no 125678234"
        ]
        for pattern in policy_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                value = match.group(1) if match.lastindex else match.group()
                entities.append({
                    "type": "policy_number",
                    "value": value,
                    "confidence": 0.9,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "english"
                })
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.finditer(email_pattern, text)
        for match in matches:
            entities.append({
                "type": "email",
                "value": match.group(),
                "confidence": 0.95,
                "context": self._get_context(text, match.start(), match.end()),
                "language": "english"
            })
        
        # Phone number patterns (Indian formats)
        phone_patterns = [
            r'\b[6-9]\d{9}\b',  # Indian mobile: 9876543210
            r'\b\d{10}\b',  # 10-digit numbers
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # 123-456-7890
            r'\+91[-.\s]?\d{10}\b'  # +91-9876543210
        ]
        for pattern in phone_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                entities.append({
                    "type": "phone_number",
                    "value": match.group(),
                    "confidence": 0.85,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "english"
                })
        
        # Account number patterns
        account_patterns = [
            r'\baccount\s*(?:no|number|num)?[\s:]*([A-Za-z0-9]{8,20})\b',
            r'\bbank\s*account[\s:]*([A-Za-z0-9]{8,20})\b'
        ]
        for pattern in account_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                value = match.group(1) if match.lastindex else match.group()
                entities.append({
                    "type": "account_number",
                    "value": value,
                    "confidence": 0.85,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "english"
                })
        
        # Amount pattern (Indian currency formats)
        amount_patterns = [
            r'(?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d{2})?',
            r'\$\s*[\d,]+(?:\.\d{2})?',
            r'\b\d+\s*(?:rupees?|rupaye?)\b'
        ]
        for pattern in amount_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": "amount",
                    "value": match.group(),
                    "confidence": 0.9,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "english"
                })
        
        # Location patterns (Indian cities and common area names)
        location_patterns = [
            r'\b(Delhi|Mumbai|Bangalore|Chennai|Kolkata|Hyderabad|Pune|Ahmedabad|Jaipur|Lucknow|Kanpur|Nagpur|Indore|Bhopal|Visakhapatnam|Patna|Vadodara|Ghaziabad|Ludhiana|Agra|Nashik|Faridabad|Meerut|Rajkot|Kalyan|Vasai|Varanasi|Srinagar|Aurangabad|Dhanbad|Amritsar|Navi Mumbai|Allahabad|Ranchi|Howrah|Coimbatore|Jabalpur|Gwalior|Vijayawada|Jodhpur|Madurai|Raipur|Kota)\b',
            r'\b([A-Z][a-z]+\s*(?:Nagar|Vihar|Colony|Park|Market|Road|Street))\b',
            r'\bnearest\s+branch\b'
        ]
        for pattern in location_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": "location",
                    "value": match.group(),
                    "confidence": 0.8,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "english"
                })
        
        # Family member patterns
        family_patterns = [
            r'\b(daughter|son|child|papa|father|mother|wife|husband|beti|beta|bachcha|bacha)\b',
            r'\b(\d+)\s*(?:year|month|yr|mnth)\s*old\s*(?:daughter|son|child|beti|beta)\b'
        ]
        for pattern in family_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": "family_member",
                    "value": match.group(),
                    "confidence": 0.85,
                    "context": self._get_context(text, match.start(), match.end()),
                    "language": "hinglish"
                })
        
        return entities
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """
        Get surrounding context for an entity
        
        Args:
            text: Full text
            start: Start position of entity
            end: End position of entity
            window: Number of characters to include on each side
            
        Returns:
            Context string
        """
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].strip()
    
    def _merge_entities(
        self,
        pattern_entities: List[Dict[str, Any]],
        llm_entities: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Merge entities from pattern-based and LLM extraction
        
        Args:
            pattern_entities: Entities from regex patterns
            llm_entities: Entities from LLM
            
        Returns:
            Merged list of unique entities
        """
        # Use dictionary to deduplicate
        entity_map = {}
        
        # Add pattern-based entities (higher confidence)
        for entity in pattern_entities:
            key = f"{entity['type']}:{entity['value'].lower().strip()}"
            if key not in entity_map or entity['confidence'] > entity_map[key]['confidence']:
                entity_map[key] = entity
        
        # Add LLM entities (don't override pattern-based ones)
        for entity in llm_entities:
            key = f"{entity['type']}:{entity['value'].lower().strip()}"
            if key not in entity_map:
                entity_map[key] = entity
        
        return list(entity_map.values())