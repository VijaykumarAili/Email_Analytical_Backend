from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List, Dict


class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # Database
    database_url: str = "postgresql+psycopg2://postgres:postgres123@localhost:5432/email_analytics"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # LLM Configuration
    llm_api_url: str = "https://dev.assisto.tech/ollama/api/generate"
    llm_model: str = "qwen3:8b"
    llm_timeout: int = 120
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8002
    api_reload: bool = True
    
    # Email Processing
    max_concurrent_processing: int = 10
    batch_size: int = 20
    
    # Logging
    log_level: str = "INFO"
    
    # Email Categories (extensible)
    email_categories: List[str] = [
        "complaint",
        "service_request",
        "surrender",
        "address_change",
        "policy_revival",
        "general_inquiry",
        "premium_payment",
        "claim_request",
        "legal_threat",
        "other"
    ]
    
    # Priority Levels
    priority_levels: List[str] = ["low", "medium", "high", "urgent"]
    
    # Entity Types
    entity_types: List[str] = [
        "policy_number",
        "customer_name",
        "email",
        "phone_number",
        "date",
        "amount"
    ]

    # Organization Departments
    departments: List[str] = [
        "Customer Service",
        "Business Department",
        "Claims Department",
        "Customer Experience Team",
        "Escalation Desk",
        "IT Support",
        "Legal & Compliance"
    ]

    # Default Category -> Department Mapping
    department_map: Dict[str, str] = {
        "premium_payment": "Business Department",
        "surrender": "Business Department",
        "policy_revival": "Business Department",
        "claim_request": "Claims Department",
        "address_change": "Customer Service",
        "general_inquiry": "Customer Service",
        "service_request": "Customer Service",
        "complaint": "Customer Experience Team",
        "legal_threat": "Legal & Compliance"
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()