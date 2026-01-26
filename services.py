from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from models import (
    Email, EmailEntity, EmailResponse, ProcessingLog,
    FeedbackCorrection, CategoryStats, EmailStatus, PriorityLevel
)
from schemas import (
    EmailCreate, EmailBatchCreate, FeedbackCorrectionCreate,
    ResponseApproval, EmailListResponse
)
from orchestrator import EmailProcessingOrchestrator
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Service for email-related operations"""
    
    def __init__(self, orchestrator: EmailProcessingOrchestrator):
        """
        Initialize email service
        
        Args:
            orchestrator: Email processing orchestrator
        """
        self.orchestrator = orchestrator
    
    def create_email(
        self,
        db: Session,
        email_data: EmailCreate,
        process_immediately: bool = True
    ) -> Email:
        """
        Create new email and optionally process it
        
        Args:
            db: Database session
            email_data: Email data
            process_immediately: Whether to process email immediately
            
        Returns:
            Created email object
        """
        # Create email record
        email = Email(
            subject=email_data.subject,
            body=email_data.body,
            sender_email=email_data.sender_email,
            received_at=email_data.received_at or datetime.utcnow(),
            raw_content=email_data.raw_content,
            metadata=email_data.metadata,
            status=EmailStatus.PENDING
        )
        
        db.add(email)
        db.commit()
        db.refresh(email)
        
        logger.info(f"Created email ID: {email.id}")
        
        # Process email if requested
        if process_immediately:
            self.process_email(db, email.id)
        
        return email
    
    def create_batch(
        self,
        db: Session,
        batch_data: EmailBatchCreate,
        process_immediately: bool = True
    ) -> List[Email]:
        """
        Create multiple emails in batch
        
        Args:
            db: Database session
            batch_data: Batch email data
            process_immediately: Whether to process emails immediately
            
        Returns:
            List of created emails
        """
        emails = []
        
        for email_data in batch_data.emails:
            email = Email(
                subject=email_data.subject,
                body=email_data.body,
                sender_email=email_data.sender_email,
                received_at=email_data.received_at or datetime.utcnow(),
                raw_content=email_data.raw_content,
                metadata=email_data.metadata,
                status=EmailStatus.PENDING
            )
            emails.append(email)
        
        db.add_all(emails)
        db.commit()
        
        logger.info(f"Created batch of {len(emails)} emails")
        
        # Process emails if requested
        if process_immediately:
            for email in emails:
                db.refresh(email)
                self.process_email(db, email.id)
        
        return emails
    
    def process_email(self, db: Session, email_id: int) -> Dict[str, Any]:
        """
        Process email through orchestrator
        
        Args:
            db: Database session
            email_id: Email ID
            
        Returns:
            Processing result
        """
        email = db.query(Email).filter(Email.id == email_id).first()
        if not email:
            raise ValueError(f"Email {email_id} not found")
        
        # Update status
        email.status = EmailStatus.PROCESSING
        db.commit()
        
        try:
            # Process through orchestrator
            result = self.orchestrator.process_email(
                subject=email.subject,
                body=email.body,
                generate_response=True
            )
            
            if result["status"] == "success":
                # Store classification
                classification = result["classification"]
                email.category = classification["category"]
                email.category_confidence = classification["confidence"]
                
                # Store prioritization
                prioritization = result["prioritization"]
                email.priority = PriorityLevel(prioritization["priority"])
                email.priority_score = prioritization["priority_score"]
                
                # Store entities
                entities_data = result["entities"]
                for entity in entities_data["entities"]:
                    email_entity = EmailEntity(
                        email_id=email.id,
                        entity_type=entity["type"],
                        entity_value=entity["value"],
                        confidence=entity.get("confidence"),
                        context=entity.get("context")
                    )
                    db.add(email_entity)
                
                # Store response if generated
                if result.get("response"):
                    response_data = result["response"]
                    email_response = EmailResponse(
                        email_id=email.id,
                        response_text=response_data["response_text"],
                        response_type=response_data["response_type"],
                        original_response=response_data["response_text"]
                    )
                    db.add(email_response)
                
                # Store processing logs
                for log in result["processing_log"]:
                    processing_log = ProcessingLog(
                        email_id=email.id,
                        agent_name=log["agent"],
                        step=log["agent"],
                        status=log["status"],
                        output_data=log.get("result"),
                        error_message=log.get("error"),
                        execution_time_ms=log["execution_time_ms"]
                    )
                    db.add(processing_log)
                
                # Update email status
                email.status = EmailStatus.COMPLETED
                email.processed_at = datetime.utcnow()
                
            else:
                # Processing failed
                email.status = EmailStatus.FAILED
                
                # Log error
                processing_log = ProcessingLog(
                    email_id=email.id,
                    agent_name="orchestrator",
                    step="orchestrator",
                    status="failed",
                    error_message=result.get("error"),
                    execution_time_ms=result.get("processing_time_ms", 0)
                )
                db.add(processing_log)
            
            db.commit()
            db.refresh(email)
            
            logger.info(f"Email {email_id} processed: {email.status}")
            
            return result
            
        except Exception as e:
            email.status = EmailStatus.FAILED
            db.commit()
            logger.error(f"Failed to process email {email_id}: {str(e)}")
            raise
    
    def get_email(self, db: Session, email_id: int) -> Optional[Email]:
        """Get email by ID"""
        return db.query(Email).filter(Email.id == email_id).first()
    
    def list_emails(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[EmailStatus] = None,
        category: Optional[str] = None,
        priority: Optional[PriorityLevel] = None
    ) -> EmailListResponse:
        """
        List emails with filtering and pagination
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by status
            category: Filter by category
            priority: Filter by priority
            
        Returns:
            Paginated email list
        """
        query = db.query(Email)
        
        # Apply filters
        if status:
            query = query.filter(Email.status == status)
        if category:
            query = query.filter(Email.category == category)
        if priority:
            query = query.filter(Email.priority == priority)
        
        # Get total count
        total = query.count()
        
        # Get paginated results
        emails = query.order_by(Email.received_at.desc()).offset(skip).limit(limit).all()
        
        return EmailListResponse(
            total=total,
            page=skip // limit + 1,
            page_size=limit,
            emails=emails
        )
    
    def add_feedback(
        self,
        db: Session,
        feedback_data: FeedbackCorrectionCreate
    ) -> FeedbackCorrection:
        """
        Add human feedback/correction
        
        Args:
            db: Database session
            feedback_data: Feedback data
            
        Returns:
            Created feedback correction
        """
        feedback = FeedbackCorrection(
            email_id=feedback_data.email_id,
            correction_type=feedback_data.correction_type,
            original_value=feedback_data.original_value,
            original_confidence=feedback_data.original_confidence,
            corrected_value=feedback_data.corrected_value,
            corrected_by=feedback_data.corrected_by,
            notes=feedback_data.notes
        )
        
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
        
        logger.info(f"Added feedback for email {feedback_data.email_id}")
        
        return feedback
    
    def approve_response(
        self,
        db: Session,
        approval_data: ResponseApproval
    ) -> EmailResponse:
        """
        Approve or modify auto-generated response
        
        Args:
            db: Database session
            approval_data: Approval data
            
        Returns:
            Updated email response
        """
        response = db.query(EmailResponse).filter(
            EmailResponse.email_id == approval_data.email_id
        ).first()
        
        if not response:
            raise ValueError(f"No response found for email {approval_data.email_id}")
        
        response.is_approved = approval_data.is_approved
        response.reviewed_by = approval_data.reviewed_by
        response.reviewed_at = datetime.utcnow()
        
        if approval_data.modified_response:
            response.modified_response = approval_data.modified_response
        
        db.commit()
        db.refresh(response)
        
        logger.info(f"Response for email {approval_data.email_id} approved")
        
        return response


class AnalyticsService:
    """Service for analytics and dashboard data"""
    
    @staticmethod
    def get_dashboard_stats(db: Session) -> Dict[str, Any]:
        """
        Get dashboard statistics
        
        Args:
            db: Database session
            
        Returns:
            Dashboard statistics
        """
        # Total counts
        total_emails = db.query(func.count(Email.id)).scalar()
        processed_emails = db.query(func.count(Email.id)).filter(
            Email.status == EmailStatus.COMPLETED
        ).scalar()
        pending_emails = db.query(func.count(Email.id)).filter(
            Email.status == EmailStatus.PENDING
        ).scalar()
        failed_emails = db.query(func.count(Email.id)).filter(
            Email.status == EmailStatus.FAILED
        ).scalar()
        
        # Category distribution
        category_dist = db.query(
            Email.category,
            func.count(Email.id).label('count'),
            func.avg(Email.category_confidence).label('avg_confidence')
        ).filter(
            Email.category.isnot(None)
        ).group_by(Email.category).all()
        
        # Priority distribution
        priority_dist = db.query(
            Email.priority,
            func.count(Email.id).label('count')
        ).filter(
            Email.priority.isnot(None)
        ).group_by(Email.priority).all()
        
        # Average processing time
        avg_processing_time = db.query(
            func.avg(ProcessingLog.execution_time_ms)
        ).filter(
            ProcessingLog.status == 'success'
        ).scalar() or 0
        
        # Top entities
        top_entities = db.query(
            EmailEntity.entity_type,
            func.count(EmailEntity.id).label('count')
        ).group_by(
            EmailEntity.entity_type
        ).order_by(
            func.count(EmailEntity.id).desc()
        ).limit(10).all()
        
        return {
            "total_emails": total_emails or 0,
            "processed_emails": processed_emails or 0,
            "pending_emails": pending_emails or 0,
            "failed_emails": failed_emails or 0,
            "category_distribution": [
                {
                    "category": cat,
                    "email_count": count,
                     "avg_processing_time_ms": 0.0, 
                    "avg_confidence": float(avg_conf) if avg_conf else 0,
                    "date": datetime.utcnow()   
                }
                for cat, count, avg_conf in category_dist
            ],
            "priority_distribution": {
                str(priority): count for priority, count in priority_dist
            },
            "avg_processing_time_ms": float(avg_processing_time),
            "top_entities": [
                {"entity_type": ent_type, "count": count}
                for ent_type, count in top_entities
            ]
        }
    
    @staticmethod
    def get_turnaround_trend(
        db: Session,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get turnaround time trend
        
        Args:
            db: Database session
            days: Number of days to include
            
        Returns:
            List of daily statistics
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        trend_data = db.query(
            func.date(Email.processed_at).label('date'),
            func.count(Email.id).label('email_count'),
            func.avg(ProcessingLog.execution_time_ms).label('avg_time')
        ).join(
            ProcessingLog, Email.id == ProcessingLog.email_id
        ).filter(
            and_(
                Email.processed_at >= start_date,
                Email.status == EmailStatus.COMPLETED
            )
        ).group_by(
            func.date(Email.processed_at)
        ).order_by(
            func.date(Email.processed_at)
        ).all()
        
        return [
            {
                "date": str(date),
                "email_count": count,
                "avg_processing_time_ms": float(avg_time) if avg_time else 0
            }
            for date, count, avg_time in trend_data
        ]