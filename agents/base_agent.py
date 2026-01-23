from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from llm_client import LLMClient
import logging
import time

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all AI agents
    Provides common functionality and interface
    """
    
    def __init__(
        self,
        name: str,
        llm_client: Optional[LLMClient] = None,
        temperature: float = 0.7
    ):
        """
        Initialize base agent
        
        Args:
            name: Agent name for logging and tracking
            llm_client: LLM client instance (creates new if None)
            temperature: Default temperature for LLM calls
        """
        self.name = name
        self.llm_client = llm_client or LLMClient()
        self.temperature = temperature
        self.execution_times = []
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input and return result
        
        Args:
            input_data: Input data for processing
            
        Returns:
            Processing result with agent-specific output
        """
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Get system prompt for this agent
        
        Returns:
            System prompt string
        """
        pass
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute agent processing with timing and error handling
        
        Args:
            input_data: Input data for processing
            
        Returns:
            Result dictionary with metadata
        """
        start_time = time.time()
        
        try:
            logger.info(f"[{self.name}] Starting processing")
            
            result = self.process(input_data)
            
            execution_time_ms = (time.time() - start_time) * 1000
            self.execution_times.append(execution_time_ms)
            
            logger.info(f"[{self.name}] Completed in {execution_time_ms:.2f}ms")
            
            return {
                "agent": self.name,
                "status": "success",
                "result": result,
                "execution_time_ms": execution_time_ms,
                "error": None
            }
            
        except Exception as e:
            execution_time_ms = (time.time() - start_time) * 1000
            logger.error(f"[{self.name}] Failed after {execution_time_ms:.2f}ms: {str(e)}")
            
            return {
                "agent": self.name,
                "status": "failed",
                "result": None,
                "execution_time_ms": execution_time_ms,
                "error": str(e)
            }
    
    def get_avg_execution_time(self) -> float:
        """
        Get average execution time
        
        Returns:
            Average execution time in milliseconds
        """
        if not self.execution_times:
            return 0.0
        return sum(self.execution_times) / len(self.execution_times)
    
    def _call_llm(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Call LLM with standard error handling
        
        Args:
            prompt: Prompt to send to LLM
            temperature: Sampling temperature (uses default if None)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        temp = temperature if temperature is not None else self.temperature
        
        result = self.llm_client.generate(
            prompt=prompt,
            system_prompt=self.get_system_prompt(),
            temperature=temp,
            max_tokens=max_tokens
        )
        
        return result["text"]
    
    def _call_llm_json(
        self,
        prompt: str,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Call LLM and parse JSON response
        
        Args:
            prompt: Prompt to send to LLM
            temperature: Sampling temperature (uses default if None)
            
        Returns:
            Parsed JSON dictionary
        """
        temp = temperature if temperature is not None else self.temperature
        
        return self.llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.get_system_prompt(),
            temperature=temp
        )
    
    def validate(self) -> bool:
        """
        Validate agent configuration and dependencies
        
        Returns:
            True if validation passes
        """
        try:
            return self.llm_client.validate_connection()
        except Exception as e:
            logger.error(f"[{self.name}] Validation failed: {str(e)}")
            return False