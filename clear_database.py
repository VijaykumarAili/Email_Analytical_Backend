"""
Script to clear all data from the database
Keeps the table structure intact
"""

from database import SessionLocal, engine
from models import (
    Email, EmailEntity, EmailResponse, ProcessingLog,
    FeedbackCorrection, CategoryStats
)
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def clear_all_data():
    """Delete all data from all tables"""
    db = SessionLocal()
    
    try:
        print("\n" + "="*70)
        print("CLEARING DATABASE")
        print("="*70)
        
        # Delete in order (respecting foreign key constraints)
        tables_to_clear = [
            ("Processing Logs", ProcessingLog),
            ("Email Responses", EmailResponse),
            ("Email Entities", EmailEntity),
            ("Feedback Corrections", FeedbackCorrection),
            ("Category Stats", CategoryStats),
            ("Emails", Email),
        ]
        
        total_deleted = 0
        
        for table_name, model in tables_to_clear:
            count = db.query(model).count()
            if count > 0:
                db.query(model).delete()
                db.commit()
                print(f"✓ Deleted {count} records from {table_name}")
                total_deleted += count
            else:
                print(f"- {table_name}: already empty")
        
        print("\n" + "="*70)
        print(f"TOTAL RECORDS DELETED: {total_deleted}")
        print("="*70)
        print("\n✓ Database cleared successfully!")
        print("Table structure is intact and ready for new data.\n")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to clear database: {str(e)}")
        print(f"\n✗ Error: {str(e)}")
        raise
    finally:
        db.close()


def reset_sequences():
    """Reset auto-increment sequences to start from 1"""
    db = SessionLocal()
    
    try:
        print("\n" + "="*70)
        print("RESETTING ID SEQUENCES")
        print("="*70)
        
        sequences = [
            "emails_id_seq",
            "email_entities_id_seq",
            "email_responses_id_seq",
            "processing_logs_id_seq",
            "feedback_corrections_id_seq",
            "category_stats_id_seq"
        ]
        
        for seq in sequences:
            try:
                db.execute(text(f"ALTER SEQUENCE {seq} RESTART WITH 1"))
                print(f"✓ Reset {seq}")
            except Exception as e:
                print(f"- {seq}: {str(e)}")
        
        db.commit()
        print("\n✓ ID sequences reset successfully!\n")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to reset sequences: {str(e)}")
        print(f"\n✗ Error: {str(e)}")
    finally:
        db.close()


def verify_empty():
    """Verify that all tables are empty"""
    db = SessionLocal()
    
    try:
        print("\n" + "="*70)
        print("VERIFICATION")
        print("="*70)
        
        tables = [
            ("Emails", Email),
            ("Email Entities", EmailEntity),
            ("Email Responses", EmailResponse),
            ("Processing Logs", ProcessingLog),
            ("Feedback Corrections", FeedbackCorrection),
            ("Category Stats", CategoryStats),
        ]
        
        all_empty = True
        
        for table_name, model in tables:
            count = db.query(model).count()
            status = "✓ Empty" if count == 0 else f"✗ Has {count} records"
            print(f"{status}: {table_name}")
            if count > 0:
                all_empty = False
        
        print("="*70)
        
        if all_empty:
            print("\n✓ All tables are empty! Database is clean.\n")
        else:
            print("\n⚠ Some tables still have data!\n")
        
        return all_empty
        
    finally:
        db.close()


def confirm_action():
    """Ask user for confirmation"""
    print("\n" + "="*70)
    print("⚠  WARNING: DATABASE CLEAR OPERATION")
    print("="*70)
    print("\nThis will DELETE ALL DATA from the following tables:")
    print("  - Emails")
    print("  - Email Entities")
    print("  - Email Responses")
    print("  - Processing Logs")
    print("  - Feedback Corrections")
    print("  - Category Stats")
    print("\nThis action CANNOT be undone!")
    print("="*70)
    
    response = input("\nType 'YES' to confirm: ").strip()
    return response == "YES"


def main():
    """Main function"""
    print("\n" + "="*70)
    print("DATABASE CLEAR UTILITY")
    print("="*70)
    
    if not confirm_action():
        print("\n✗ Operation cancelled by user.\n")
        return
    
    # Clear all data
    clear_all_data()
    
    # Reset sequences
    reset_sequences()
    
    # Verify
    verify_empty()
    
    print("="*70)
    print("DONE!")
    print("="*70)
    print("\nYou can now:")
    print("1. Start the server: python main.py")
    print("2. Submit new test emails")
    print("3. All IDs will start from 1 again\n")


if __name__ == "__main__":
    main()