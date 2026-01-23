from typing import Dict, Any, List, Optional
from agents.classification_agent import ClassificationAgent
from agents.entity_extraction_agent import EntityExtractionAgent
from agents.prioritization_agent import PrioritizationAgent
from agents.response_generation_agent import ResponseGenerationAgent
from llm_client import LLMClient
import logging
import time

logger = logging.getLogger(__name__)


class EmailProcessingOrchestrator:
    """
    Orchestrator that coordinates all agents to process emails
    Manages workflow, error handling, and result aggregation
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize orchestrator with all agents
        
        Args:
            llm_client: Shared LLM client (creates new if None)
        """
        self.llm_client = llm_client or LLMClient()
        
        # Initialize all agents with shared LLM client
        self.classification_agent = ClassificationAgent(llm_client=self.llm_client)
        self.entity_extraction_agent = EntityExtractionAgent(llm_client=self.llm_client)
        self.prioritization_agent = PrioritizationAgent(llm_client=self.llm_client)
        self.response_generation_agent = ResponseGenerationAgent(llm_client=self.llm_client)
        
        logger.info("EmailProcessingOrchestrator initialized with all agents")
    
    def process_email(
        self,
        subject: str,
        body: str,
        generate_response: bool = True
    ) -> Dict[str, Any]:
        """
        Process a single email through all agents
        
        Args:
            subject: Email subject
            body: Email body
            generate_response: Whether to generate auto-response
            
        Returns:
            Complete processing result with all agent outputs
        """
        start_time = time.time()
        
        email_data = {
            "subject": subject,
            "body": body
        }
        
        processing_log = []
        
        try:
            # Step 1: Classification
            logger.info("Step 1: Running classification")
            classification_result = self.classification_agent.execute(email_data)
            processing_log.append(classification_result)
            
            if classification_result["status"] != "success":
                raise Exception(f"Classification failed: {classification_result['error']}")
            
            classification = classification_result["result"]
            
            # Step 2: Entity Extraction (parallel conceptually, but sequential for simplicity)
            logger.info("Step 2: Running entity extraction")
            entity_result = self.entity_extraction_agent.execute(email_data)
            processing_log.append(entity_result)
            
            if entity_result["status"] != "success":
                raise Exception(f"Entity extraction failed: {entity_result['error']}")
            
            entities = entity_result["result"]
            
            # Step 3: Prioritization (needs classification and entities)
            logger.info("Step 3: Running prioritization")
            prioritization_input = {
                **email_data,
                "category": classification["category"],
                "entities": entities["entities"]
            }
            prioritization_result = self.prioritization_agent.execute(prioritization_input)
            processing_log.append(prioritization_result)
            
            if prioritization_result["status"] != "success":
                raise Exception(f"Prioritization failed: {prioritization_result['error']}")
            
            prioritization = prioritization_result["result"]
            
            # Step 4: Response Generation (optional)
            response = None
            if generate_response:
                logger.info("Step 4: Generating response")
                response_input = {
                    **email_data,
                    "category": classification["category"],
                    "priority": prioritization["priority"],
                    "entities": entities["entities"]
                }
                response_result = self.response_generation_agent.execute(response_input)
                processing_log.append(response_result)
                
                if response_result["status"] == "success":
                    response = response_result["result"]
                else:
                    logger.warning(f"Response generation failed: {response_result['error']}")
            
            # Calculate total processing time
            total_time_ms = (time.time() - start_time) * 1000
            
            # Compile final result
            result = {
                "status": "success",
                "classification": classification,
                "entities": entities,
                "prioritization": prioritization,
                "response": response,
                "processing_time_ms": total_time_ms,
                "processing_log": processing_log
            }
            
            logger.info(f"Email processing completed in {total_time_ms:.2f}ms")
            
            return result
            
        except Exception as e:
            total_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Email processing failed after {total_time_ms:.2f}ms: {str(e)}")
            
            return {
                "status": "failed",
                "error": str(e),
                "processing_time_ms": total_time_ms,
                "processing_log": processing_log
            }
    
    def process_batch(
        self,
        emails: List[Dict[str, str]],
        generate_responses: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Process multiple emails in batch
        
        Args:
            emails: List of email dictionaries with 'subject' and 'body'
            generate_responses: Whether to generate auto-responses
            
        Returns:
            List of processing results
        """
        logger.info(f"Starting batch processing of {len(emails)} emails")
        
        results = []
        for idx, email in enumerate(emails, 1):
            logger.info(f"Processing email {idx}/{len(emails)}")
            
            result = self.process_email(
                subject=email.get("subject", ""),
                body=email.get("body", ""),
                generate_response=generate_responses
            )
            
            results.append({
                **result,
                "batch_index": idx,
                "email_subject": email.get("subject", "")[:100]  # Store truncated subject
            })
        
        logger.info(f"Batch processing completed. Success: {sum(1 for r in results if r['status'] == 'success')}/{len(emails)}")
        
        return results
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """
        Get performance statistics for all agents
        
        Returns:
            Dictionary with agent statistics
        """
        return {
            "classification_agent": {
                "avg_execution_time_ms": self.classification_agent.get_avg_execution_time()
            },
            "entity_extraction_agent": {
                "avg_execution_time_ms": self.entity_extraction_agent.get_avg_execution_time()
            },
            "prioritization_agent": {
                "avg_execution_time_ms": self.prioritization_agent.get_avg_execution_time()
            },
            "response_generation_agent": {
                "avg_execution_time_ms": self.response_generation_agent.get_avg_execution_time()
            }
        }
    
    def validate_system(self) -> Dict[str, bool]:
        """
        Validate all agents and system connectivity
        
        Returns:
            Dictionary with validation results for each component
        """
        logger.info("Running system validation")
        
        return {
            "llm_connection": self.llm_client.validate_connection(),
            "classification_agent": self.classification_agent.validate(),
            "entity_extraction_agent": self.entity_extraction_agent.validate(),
            "prioritization_agent": self.prioritization_agent.validate(),
            "response_generation_agent": self.response_generation_agent.validate()
        }