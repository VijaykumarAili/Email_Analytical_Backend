from agents.base_agent import BaseAgent
from typing import Dict, Any, List
from config import get_settings
import re

settings = get_settings()


class EntityExtractionAgent(BaseAgent):
    """
    Agent responsible for extracting key entities from emails
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="EntityExtractionAgent", temperature=0.2, **kwargs)
        self.entity_types = settings.entity_types
    
    def get_system_prompt(self) -> str:
        """Get system prompt for entity extraction"""
        entity_types_str = ", ".join(self.entity_types)
        
        return f"""You are an expert information extraction system for insurance emails.
Your task is to extract key entities from customer emails.

Entity types to extract: {entity_types_str}

Guidelines for each entity type:
- policy_number: Insurance policy numbers (often alphanumeric, e.g., POL123456, 98765432)
- customer_name: Customer's full name
- email: Email addresses
- phone_number: Phone numbers in any format
- date: Any dates mentioned (format as YYYY-MM-DD)
- amount: Monetary amounts (extract number and currency)

For each entity found:
1. Extract the exact value
2. Note the surrounding context
3. Assign a confidence score (0.0 to 1.0)

Be thorough but precise. Only extract entities you're confident about."""
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract entities from email
        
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
        prompt = f"""Extract all relevant entities from this email:

Subject: {subject}

Body: {body}

Respond with ONLY a JSON object in this exact format:
{{
    "entities": [
        {{
            "type": "entity_type",
            "value": "extracted value",
            "confidence": 0.95,
            "context": "surrounding text that contains this entity"
        }}
    ],
    "reasoning": "brief explanation of extraction approach"
}}"""
        
        result = self._call_llm_json(prompt, temperature=0.2)
        
        # Merge pattern-based and LLM-based entities
        llm_entities = result.get("entities", [])
        merged_entities = self._merge_entities(pattern_entities, llm_entities)
        
        result["entities"] = merged_entities
        
        return result
    
    def _pattern_based_extraction(self, subject: str, body: str) -> List[Dict[str, Any]]:
        """
        Extract entities using regex patterns
        
        Args:
            subject: Email subject
            body: Email body
            
        Returns:
            List of extracted entities
        """
        text = f"{subject} {body}"
        entities = []
        
        # Policy number patterns
        policy_patterns = [
            r'\b[A-Z]{2,4}\d{6,10}\b',  # e.g., POL123456
            r'\b\d{8,12}\b'  # e.g., 123456789
        ]
        for pattern in policy_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "type": "policy_number",
                    "value": match.group(),
                    "confidence": 0.9,
                    "context": self._get_context(text, match.start(), match.end())
                })
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.finditer(email_pattern, text)
        for match in matches:
            entities.append({
                "type": "email",
                "value": match.group(),
                "confidence": 0.95,
                "context": self._get_context(text, match.start(), match.end())
            })
        
        # Phone number patterns
        phone_patterns = [
            r'\b\d{10}\b',  # 1234567890
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # 123-456-7890
            r'\+\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{6,10}\b'  # +1-123-456-7890
        ]
        for pattern in phone_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                entities.append({
                    "type": "phone_number",
                    "value": match.group(),
                    "confidence": 0.85,
                    "context": self._get_context(text, match.start(), match.end())
                })
        
        # Amount pattern
        amount_pattern = r'(?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d{2})?|\$\s*[\d,]+(?:\.\d{2})?'
        matches = re.finditer(amount_pattern, text, re.IGNORECASE)
        for match in matches:
            entities.append({
                "type": "amount",
                "value": match.group(),
                "confidence": 0.9,
                "context": self._get_context(text, match.start(), match.end())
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
            key = f"{entity['type']}:{entity['value'].lower()}"
            if key not in entity_map or entity['confidence'] > entity_map[key]['confidence']:
                entity_map[key] = entity
        
        # Add LLM entities (don't override pattern-based ones)
        for entity in llm_entities:
            key = f"{entity['type']}:{entity['value'].lower()}"
            if key not in entity_map:
                entity_map[key] = entity
        
        return list(entity_map.values())