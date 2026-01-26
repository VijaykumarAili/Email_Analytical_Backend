from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from database import get_db, init_db
from schemas import (
    EmailCreate, EmailBatchCreate, EmailResponse, EmailListResponse,
    FeedbackCorrectionCreate, ResponseApproval, DashboardStats,
    TurnaroundTrend, OrchestratorResult
)
from models import EmailStatus, PriorityLevel
from services import EmailService, AnalyticsService
from orchestrator import EmailProcessingOrchestrator
from llm_client import LLMClient
from config import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="Email Analytics Backend",
    description="AI-driven email analytics engine for classification, routing, and response generation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173"],  # More specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],

)

# Initialize shared LLM client and orchestrator
llm_client = LLMClient()
orchestrator = EmailProcessingOrchestrator(llm_client=llm_client)


# Initialize services
def get_email_service():
    """Get email service instance"""
    return EmailService(orchestrator)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")
    
    # Validate system
    logger.info("Validating system components...")
    validation = orchestrator.validate_system()
    for component, is_valid in validation.items():
        status_str = "[OK]" if is_valid else "[FAILED]"
        logger.info(f"{status_str} {component}")
    
    if not all(validation.values()):
        logger.warning("Some system components failed validation!")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Email Analytics Backend API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    validation = orchestrator.validate_system()
    
    return {
        "status": "healthy" if all(validation.values()) else "degraded",
        "components": validation
    }


# ==================== EMAIL ENDPOINTS ====================

@app.post("/api/emails", response_model=EmailResponse, status_code=status.HTTP_201_CREATED)
async def create_email(
    email: EmailCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Create and process a new email
    
    - **subject**: Email subject
    - **body**: Email body content
    - **sender_email**: Sender's email address
    """
    try:
        created_email = email_service.create_email(
            db=db,
            email_data=email,
            process_immediately=True
        )
        return created_email
    except Exception as e:
        logger.error(f"Failed to create email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create email: {str(e)}"
        )


@app.post("/api/emails/batch", response_model=List[EmailResponse], status_code=status.HTTP_201_CREATED)
async def create_email_batch(
    batch: EmailBatchCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Create and process multiple emails in batch
    
    - **emails**: List of email objects to process
    """
    try:
        created_emails = email_service.create_batch(
            db=db,
            batch_data=batch,
            process_immediately=True
        )
        return created_emails
    except Exception as e:
        logger.error(f"Failed to create email batch: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create email batch: {str(e)}"
        )


@app.get("/api/emails/{email_id}", response_model=EmailResponse)
async def get_email(
    email_id: int,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Get email by ID with all processing results
    
    - **email_id**: ID of the email to retrieve
    """
    email = email_service.get_email(db, email_id)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Email {email_id} not found"
        )
    return email


@app.get("/api/emails", response_model=EmailListResponse)
async def list_emails(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    List emails with filtering and pagination
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    - **status_filter**: Filter by email status (pending, processing, completed, failed)
    - **category**: Filter by email category
    - **priority**: Filter by priority level (low, medium, high, urgent)
    """
    # Convert string parameters to enums
    status_enum = EmailStatus(status_filter) if status_filter else None
    priority_enum = PriorityLevel(priority) if priority else None
    
    return email_service.list_emails(
        db=db,
        skip=skip,
        limit=limit,
        status=status_enum,
        category=category,
        priority=priority_enum
    )


@app.post("/api/emails/{email_id}/reprocess")
async def reprocess_email(
    email_id: int,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Reprocess an email through the pipeline
    
    - **email_id**: ID of the email to reprocess
    """
    try:
        result = email_service.process_email(db, email_id)
        return {
            "message": f"Email {email_id} reprocessed successfully",
            "result": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to reprocess email {email_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reprocess email: {str(e)}"
        )


# ==================== FEEDBACK ENDPOINTS ====================

@app.post("/api/feedback", status_code=status.HTTP_201_CREATED)
async def add_feedback(
    feedback: FeedbackCorrectionCreate,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Add human feedback/correction for model learning
    
    - **email_id**: ID of the email being corrected
    - **correction_type**: Type of correction (category, entity, priority, response)
    - **original_value**: Original predicted value
    - **corrected_value**: Corrected value
    - **corrected_by**: Username/ID of person making correction
    """
    try:
        correction = email_service.add_feedback(db, feedback)
        return {
            "message": "Feedback added successfully",
            "correction_id": correction.id
        }
    except Exception as e:
        logger.error(f"Failed to add feedback: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add feedback: {str(e)}"
        )


@app.post("/api/responses/approve", status_code=status.HTTP_200_OK)
async def approve_response(
    approval: ResponseApproval,
    db: Session = Depends(get_db),
    email_service: EmailService = Depends(get_email_service)
):
    """
    Approve or modify an auto-generated response
    
    - **email_id**: ID of the email
    - **is_approved**: Whether the response is approved
    - **reviewed_by**: Username/ID of reviewer
    - **modified_response**: Modified response text (if any changes)
    """
    try:
        response = email_service.approve_response(db, approval)
        return {
            "message": "Response approved successfully",
            "response_id": response.id
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to approve response: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve response: {str(e)}"
        )


# ==================== ANALYTICS ENDPOINTS ====================

@app.get("/api/analytics/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db)
):
    """
    Get dashboard statistics
    
    Returns comprehensive statistics including:
    - Total, processed, pending, and failed email counts
    - Category distribution
    - Priority distribution
    - Average processing time
    - Top extracted entities
    """
    try:
        stats = AnalyticsService.get_dashboard_stats(db)
        return stats
    except Exception as e:
        logger.error(f"Failed to get dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard stats: {str(e)}"
        )


@app.get("/api/analytics/trends", response_model=List[TurnaroundTrend])
async def get_turnaround_trends(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Get turnaround time trends
    
    - **days**: Number of days to include in the trend (default: 7)
    
    Returns daily statistics for the specified period
    """
    try:
        trends = AnalyticsService.get_turnaround_trend(db, days)
        return trends
    except Exception as e:
        logger.error(f"Failed to get turnaround trends: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get turnaround trends: {str(e)}"
        )


@app.get("/api/analytics/agent-stats")
async def get_agent_stats():
    """
    Get performance statistics for all agents
    
    Returns average execution times for each agent
    """
    try:
        stats = orchestrator.get_agent_stats()
        return stats
    except Exception as e:
        logger.error(f"Failed to get agent stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent stats: {str(e)}"
        )


# ==================== TESTING ENDPOINTS ====================

@app.post("/api/test/process", response_model=OrchestratorResult)
async def test_process_email(
    subject: str,
    body: str,
    generate_response: bool = True
):
    """
    Test email processing without saving to database
    
    - **subject**: Email subject
    - **body**: Email body
    - **generate_response**: Whether to generate auto-response
    
    Useful for testing the processing pipeline
    """
    try:
        result = orchestrator.process_email(
            subject=subject,
            body=body,
            generate_response=generate_response
        )
        
        if result["status"] == "success":
            return {
                "email_id": 0,  # Not saved to database
                "classification": result["classification"],
                "entities": result["entities"],
                "prioritization": result["prioritization"],
                "response": result.get("response"),
                "processing_time_ms": result["processing_time_ms"],
                "status": result["status"]
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Processing failed")
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Test processing failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Test processing failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )