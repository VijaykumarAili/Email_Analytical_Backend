import requests
import json
from typing import Dict, Any, Optional, Generator
from config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMClient:
    """Generic LLM client for communicating with Ollama API"""
    
    def __init__(
        self,
        api_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None
    ):
        """
        Initialize LLM client
        
        Args:
            api_url: API endpoint URL (defaults to settings)
            model: Model name (defaults to settings)
            timeout: Request timeout in seconds (defaults to settings)
        """
        self.api_url = api_url or settings.llm_api_url
        self.model = model or settings.llm_model
        self.timeout = timeout or settings.llm_timeout
    
    def generate(
        self,
        prompt: str,
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate text using LLM
        
        Args:
            prompt: Input prompt
            stream: Whether to stream response
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            system_prompt: System prompt for context
            
        Returns:
            Dictionary containing generated text and metadata
        """
        try:
            # Combine system prompt and user prompt if provided
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": stream,
                "options": {
                    "temperature": temperature
                }
            }
            
            if max_tokens:
                payload["options"]["num_predict"] = max_tokens
            
            logger.info(f"Sending request to LLM API: {self.api_url}")
            logger.debug(f"Payload: {json.dumps(payload, indent=2)}")
            
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=self.timeout,
                stream=stream
            )
            response.raise_for_status()
            
            if stream:
                return self._handle_stream_response(response)
            else:
                return self._handle_response(response)
                
        except requests.exceptions.Timeout:
            logger.error(f"LLM request timed out after {self.timeout} seconds")
            raise Exception(f"LLM request timed out after {self.timeout} seconds")
        except requests.exceptions.RequestException as e:
            logger.error(f"LLM request failed: {str(e)}")
            raise Exception(f"LLM request failed: {str(e)}")
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle non-streaming response"""
        try:
            response_text = response.text.strip()
            
            # Log raw response for debugging
            logger.debug(f"Raw LLM response: {response_text[:200]}...")
            
            if not response_text:
                logger.error("LLM returned empty response")
                raise Exception("LLM returned empty response")
            
            # For non-streaming, we might get multiple JSON objects
            # We'll concatenate all responses
            full_response = ""
            lines = response_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                try:
                    data = json.loads(line)
                    if "response" in data:
                        full_response += data["response"]
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse line: {line[:100]}")
                    continue
            
            if not full_response:
                logger.error(f"No valid response found in LLM output: {response_text[:500]}")
                raise Exception("LLM did not return valid response")
            
            return {
                "text": full_response.strip(),
                "model": self.model,
                "done": True
            }
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response: {str(e)}")
            logger.error(f"Response text: {response.text[:500]}")
            raise Exception(f"Failed to parse LLM response: {str(e)}")
    
    def _handle_stream_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle streaming response"""
        full_response = ""
        
        try:
            for line in response.iter_lines():
                if line:
                    data = json.loads(line.decode('utf-8'))
                    if "response" in data:
                        full_response += data["response"]
                    if data.get("done", False):
                        break
            
            return {
                "text": full_response.strip(),
                "model": self.model,
                "done": True
            }
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse streaming LLM response: {str(e)}")
            raise Exception(f"Failed to parse streaming LLM response: {str(e)}")
    
    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output
        
        Args:
            prompt: Input prompt
            system_prompt: System prompt
            temperature: Lower temperature for more consistent JSON
            
        Returns:
            Parsed JSON dictionary
        """
        # Add JSON formatting instruction
        json_instruction = "\n\nYou must respond with ONLY valid JSON. Do not include any explanations, markdown formatting, or code blocks. Just pure JSON."
        full_prompt = prompt + json_instruction
        
        result = self.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            stream=False
        )
        
        text = result["text"].strip()
        
        # Log the response for debugging
        logger.debug(f"LLM JSON response (raw): {text[:300]}...")
        
        if not text:
            logger.error("LLM returned empty text for JSON generation")
            raise Exception("LLM returned empty response")
        
        try:
            # Remove markdown code blocks if present
            cleaned_text = text
            
            # Remove ```json and ```
            if "```json" in cleaned_text:
                cleaned_text = cleaned_text.split("```json")[1]
            if "```" in cleaned_text:
                cleaned_text = cleaned_text.split("```")[0]
            
            cleaned_text = cleaned_text.strip()
            
            # Try to find JSON object
            # Sometimes LLM adds explanation before/after JSON
            start_idx = cleaned_text.find('{')
            end_idx = cleaned_text.rfind('}')
            
            if start_idx != -1 and end_idx != -1:
                cleaned_text = cleaned_text[start_idx:end_idx+1]
            
            logger.debug(f"Cleaned JSON: {cleaned_text[:200]}...")
            
            # Parse JSON
            parsed = json.loads(cleaned_text)
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM response: {str(e)}")
            logger.error(f"Original response: {text[:500]}")
            logger.error(f"Cleaned response: {cleaned_text[:500] if 'cleaned_text' in locals() else 'N/A'}")
            
            # Return a fallback structure for classification
            logger.warning("Returning fallback JSON structure")
            return {
                "category": "other",
                "confidence": 0.1,
                "reasoning": "Failed to parse LLM response",
                "entities": [],
                "priority": "medium",
                "priority_score": 0.5
            }
    
    def validate_connection(self) -> bool:
        """
        Validate connection to LLM API
        
        Returns:
            True if connection is successful
        """
        try:
            logger.info("Validating LLM connection...")
            result = self.generate(
                prompt="Hello",
                temperature=0.1
            )
            is_valid = bool(result.get("text"))
            logger.info(f"LLM validation: {'SUCCESS' if is_valid else 'FAILED'}")
            return is_valid
        except Exception as e:
            logger.error(f"LLM connection validation failed: {str(e)}")
            return False