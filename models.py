from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, Boolean, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class EmailStatus(str, enum.Enum):
    """Email processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class PriorityLevel(str, enum.Enum):
    """Priority levels for emails"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    sender_email = Column(String(255), nullable=False, index=True)
    received_at = Column(DateTime, default=datetime.utcnow, index=True)

    status = Column(Enum(EmailStatus), default=EmailStatus.PENDING, index=True)
    processed_at = Column(DateTime, nullable=True)

    category = Column(String(100), nullable=True, index=True)
    category_confidence = Column(Float, nullable=True)

    priority = Column(Enum(PriorityLevel), nullable=True, index=True)
    priority_score = Column(Float, nullable=True)

    raw_content = Column(Text, nullable=True)
    email_metadata = Column(JSON, nullable=True)  # ✅ FIX

    entities = relationship("EmailEntity", back_populates="email", cascade="all, delete-orphan")
    response = relationship("EmailResponse", back_populates="email", uselist=False, cascade="all, delete-orphan")
    routing = relationship("EmailRouting", back_populates="email", uselist=False, cascade="all, delete-orphan")
    processing_logs = relationship("ProcessingLog", back_populates="email", cascade="all, delete-orphan")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class EmailEntity(Base):
    """Extracted entities from emails"""
    __tablename__ = "email_entities"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, index=True)
    
    entity_type = Column(String(100), nullable=False, index=True)
    entity_value = Column(String(500), nullable=False)
    confidence = Column(Float, nullable=True)
    
    # Additional context
    context = Column(Text, nullable=True)
    start_position = Column(Integer, nullable=True)
    end_position = Column(Integer, nullable=True)
    
    # Relationship
    email = relationship("Email", back_populates="entities")
    
    created_at = Column(DateTime, default=datetime.utcnow)

class EmailRouting(Base):
    """Routing decisions for emails"""
    __tablename__ = "email_routing"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, unique=True, index=True)
    
    department = Column(String(100), nullable=False, index=True)
    team_id = Column(String(100), nullable=True)
    routing_reason = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    
    # Relationship
    email = relationship("Email", back_populates="routing")
    
    created_at = Column(DateTime, default=datetime.utcnow)

class EmailResponse(Base):
    """Auto-generated responses for emails"""
    __tablename__ = "email_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, unique=True, index=True)
    
    response_text = Column(Text, nullable=False)
    response_type = Column(String(100), nullable=True)  # acknowledgment, full_response, etc.
    
    # Human review
    is_approved = Column(Boolean, default=False)
    reviewed_by = Column(String(255), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    
    # Modifications
    original_response = Column(Text, nullable=True)
    modified_response = Column(Text, nullable=True)
    
    # Relationship
    email = relationship("Email", back_populates="response")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ProcessingLog(Base):
    """Logs for email processing pipeline"""
    __tablename__ = "processing_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, index=True)
    
    agent_name = Column(String(100), nullable=False, index=True)
    step = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)
    
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    execution_time_ms = Column(Float, nullable=True)
    
    # Relationship
    email = relationship("Email", back_populates="processing_logs")
    
    created_at = Column(DateTime, default=datetime.utcnow)


class FeedbackCorrection(Base):
    """Human-in-the-loop corrections for model learning"""
    __tablename__ = "feedback_corrections"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False, index=True)
    
    correction_type = Column(String(100), nullable=False)  # category, entity, priority, response
    
    # Original prediction
    original_value = Column(String(500), nullable=True)
    original_confidence = Column(Float, nullable=True)
    
    # Corrected value
    corrected_value = Column(String(500), nullable=False)
    
    # Feedback metadata
    corrected_by = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    
    # Learning status
    is_incorporated = Column(Boolean, default=False)
    incorporated_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class CategoryStats(Base):
    """Statistics for email categories (for dashboard)"""
    __tablename__ = "category_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), nullable=False, index=True)
    
    date = Column(DateTime, nullable=False, index=True)
    email_count = Column(Integer, default=0)
    avg_processing_time_ms = Column(Float, nullable=True)
    avg_confidence = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


    