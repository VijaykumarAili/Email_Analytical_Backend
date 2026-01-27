import requests
import json
import logging
import re
from typing import Dict, Any, Optional
from config import get_settings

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
        self.api_url = api_url or settings.llm_api_url
        self.model = model or settings.llm_model
        self.timeout = timeout or settings.llm_timeout

    def _clean_content(self, text: str) -> str:
        """Removes reasoning thoughts and excessive formatting artifacts."""
        if not text:
            return text

        # 1. Remove <think>...</think> blocks (DeepSeek/Reasoning models)
        # We do this first to ensure internal thoughts are never processed
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # 2. Remove any other remaining XML-like tags
        text = re.sub(r'<[^>]+>', '', text, flags=re.DOTALL)
        
        # 3. Remove common LLM conversational filler/prefixes
        filters = [
            r"^Certainly!.*?\n",
            r"^Sure!.*?\n",
            r"^Here is.*?\n",
            r"^Here you go:.*?\n",
            r"^As an AI language model,.*?\n",
        ]
        for pattern in filters:
            text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # 4. Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text) 
        text = re.sub(r' {2,}', ' ', text)
        
        return text.strip()

    def generate(
        self,
        prompt: str,
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate text using LLM via Ollama API"""
        try:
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
            
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            # Ollama returns multiple JSON objects if not streaming but multiple parts exist
            full_response = ""
            for line in response.text.strip().split('\n'):
                if line:
                    data = json.loads(line)
                    full_response += data.get("response", "")
            
            return {
                "text": self._clean_content(full_response),
                "raw_text": full_response, # Keep raw just in case
                "model": self.model,
                "done": True
            }
                
        except Exception as e:
            logger.error(f"LLM request failed: {str(e)}")
            raise Exception(f"LLM request failed: {str(e)}")

    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """Generate and parse structured JSON output"""
        
        # Strict instructions to avoid thoughts in JSON mode
        json_instruction = (
            "\n\nReturn ONLY a valid JSON object. "
            "Do not include <think> tags or any conversational text."
        )
        
        result = self.generate(
            prompt=prompt + json_instruction,
            system_prompt=system_prompt,
            temperature=temperature
        )
        
        # Use the raw text for JSON parsing to avoid _clean_content breaking formatting
        raw_output = result.get("raw_text", "")

        try:
            # Find the first '{' and the last '}' to extract the JSON block
            match = re.search(r'(\{.*\})', raw_output, re.DOTALL)
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            
            # Fallback to standard parsing if regex fails
            return json.loads(raw_output)
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"JSON Parse Error: {str(e)}")
            return {
                "category": "error",
                "reasoning": "Failed to parse LLM response",
                "original_text": raw_output[:100]
            }

    def validate_connection(self) -> bool:
        """Check if the LLM API is reachable"""
        try:
            res = self.generate(prompt="hi", max_tokens=5)
            return bool(res.get("text"))
        except:
            return False