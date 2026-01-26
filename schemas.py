from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class EmailStatusEnum(str, Enum):
    """Email processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class PriorityLevelEnum(str, Enum):
    """Priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


# Request Schemas
class EmailCreate(BaseModel):
    """Schema for creating a new email"""
    subject: str = Field(..., min_length=1, max_length=500)
    body: str = Field(..., min_length=1)
    sender_email: EmailStr
    received_at: Optional[datetime] = None
    raw_content: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class EmailBatchCreate(BaseModel):
    """Schema for batch email creation"""
    emails: List[EmailCreate]


class FeedbackCorrectionCreate(BaseModel):
    """Schema for creating feedback correction"""
    email_id: int
    correction_type: str = Field(..., description="category, entity, priority, or response")
    original_value: Optional[str] = None
    original_confidence: Optional[float] = None
    corrected_value: str
    corrected_by: Optional[str] = None
    notes: Optional[str] = None


class ResponseApproval(BaseModel):
    """Schema for approving/modifying auto-generated response"""
    email_id: int
    is_approved: bool
    reviewed_by: str
    modified_response: Optional[str] = None


# Response Schemas
class EntityResponse(BaseModel):
    """Schema for entity extraction response"""
    id: int
    email_id: int
    entity_type: str
    entity_value: str
    confidence: Optional[float]
    context: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class EmailResponseData(BaseModel):
    """Schema for auto-generated response"""
    id: int
    email_id: int
    response_text: str
    response_type: Optional[str]
    is_approved: bool
    reviewed_by: Optional[str]
    reviewed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class EmailRoutingResponse(BaseModel):
    """Schema for email routing decision"""
    id: int
    email_id: int
    department: str
    team_id: Optional[str]
    routing_reason: Optional[str]
    confidence: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True

class ProcessingLogResponse(BaseModel):
    """Schema for processing log"""
    id: int
    email_id: int
    agent_name: str
    step: str
    status: str
    execution_time_ms: Optional[float]
    error_message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class EmailResponse(BaseModel):
    """Schema for email response"""
    id: int
    subject: str
    body: str
    sender_email: str
    received_at: datetime
    status: EmailStatusEnum
    processed_at: Optional[datetime]
    category: Optional[str]
    category_confidence: Optional[float]
    priority: Optional[PriorityLevelEnum]
    priority_score: Optional[float]
    entities: List[EntityResponse] = []
    response: Optional[EmailResponseData] = None
    processing_logs: List[ProcessingLogResponse] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EmailListResponse(BaseModel):
    """Schema for paginated email list"""
    total: int
    page: int
    page_size: int
    emails: List[EmailResponse]


# Agent Output Schemas
class ClassificationResult(BaseModel):
    """Result from classification agent"""
    category: str
    confidence: float
    reasoning: Optional[str] = None


class EntityExtractionResult(BaseModel):
    """Result from entity extraction agent"""
    entities: List[Dict[str, Any]]
    reasoning: Optional[str] = None


class PrioritizationResult(BaseModel):
    """Result from prioritization agent"""
    priority: PriorityLevelEnum
    priority_score: float
    reasoning: Optional[str] = None

class RoutingResult(BaseModel):
    """Result from routing agent"""
    department: str
    team_id: str
    routing_reason: str
    confidence: float = 1.0

class ResponseGenerationResult(BaseModel):
    """Result from response generation agent"""
    response_text: str
    response_type: str
    confidence: Optional[float] = None


class OrchestratorResult(BaseModel):
    """Complete result from orchestrator"""
    email_id: int
    classification: ClassificationResult
    entities: EntityExtractionResult
    prioritization: PrioritizationResult
    routing: Optional[RoutingResult] = None
    response: Optional[ResponseGenerationResult] = None
    processing_time_ms: float
    status: str


# Dashboard Schemas
class CategoryStatsResponse(BaseModel):
    """Schema for category statistics"""
    category: str
    email_count: int
    avg_processing_time_ms: Optional[float]
    avg_confidence: Optional[float]
    date: datetime


class DashboardStats(BaseModel):
    """Schema for dashboard statistics"""
    total_emails: int
    processed_emails: int
    pending_emails: int
    failed_emails: int
    category_distribution: List[CategoryStatsResponse]
    priority_distribution: Dict[str, int]
    avg_processing_time_ms: float
    top_entities: List[Dict[str, Any]]


class TurnaroundTrend(BaseModel):
    """Schema for turnaround time trends"""
    date: datetime
    avg_processing_time_ms: float
    email_count: int