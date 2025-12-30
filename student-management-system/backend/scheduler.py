from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from backend import models
from backend.utils import generate_challan_number, generate_monthly_attendance_excel, generate_monthly_fees_received_excel, generate_monthly_fees_pending_excel
from datetime import datetime, timedelta
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_monthly_challans():
    """
    Generate fee challans for all active students on the 1st of every month
    """
    try:
        logger.info("Starting automatic monthly challan generation...")
        
        # Get all active students
        students = models.get_all_students(status='active')
        
        if not students:
            logger.info("No active students found")
            return
        
        # Get current month and year
        now = datetime.now()
        current_month = now.strftime('%B')
        current_year = now.year
        
        # Calculate due date (10th of current month)
        due_date = datetime(current_year, now.month, 10).strftime('%Y-%m-%d')
        
        generated_count = 0
        error_count = 0
        
        for student in students:
            try:
                # Get fee structure for student's class
                fee_structure = models.get_fee_structure_by_class(student['class'])
                
                if not fee_structure:
                    logger.warning(f"No fee structure found for class {student['class']} (Student: {student['student_id']})")
                    continue
                
                # Check if challan already exists for this month
                from backend.models import get_db_connection
                conn = get_db_connection()
                existing = conn.execute('''
                    SELECT id FROM fee_records 
                    WHERE student_id = ? AND month = ? AND year = ?
                ''', (student['id'], current_month, current_year)).fetchone()
                conn.close()
                
                if existing:
                    logger.info(f"Challan already exists for {student['student_id']} for {current_month} {current_year}")
                    continue
                
                # Create challan data
                challan_data = {
                    'challan_number': generate_challan_number(),
                    'student_id': student['id'],
                    'month': current_month,
                    'year': current_year,
                    'amount': fee_structure['monthly_fee'],
                    'due_date': due_date
                }
                
                # Create fee record
                models.create_fee_record(challan_data)
                generated_count += 1
                logger.info(f"Generated challan for {student['student_id']} - {student['first_name']} {student['last_name']}")
                
            except Exception as e:
                error_count += 1
                logger.error(f"Error generating challan for student {student['student_id']}: {str(e)}")
        
        logger.info(f"Automatic challan generation completed. Generated: {generated_count}, Errors: {error_count}")
        
    except Exception as e:
        logger.error(f"Error in automatic challan generation: {str(e)}")

def generate_monthly_reports():
    """
    Generate monthly Excel reports for attendance and fees at the end of each month
    """
    try:
        logger.info("Starting automatic monthly report generation...")
        
        # Get previous month and year
        now = datetime.now()
        if now.month == 1:
            report_month = 12
            report_year = now.year - 1
        else:
            report_month = now.month - 1
            report_year = now.year
        
        # Generate attendance report
        try:
            attendance_file = generate_monthly_attendance_excel(report_year, report_month)
            logger.info(f"Generated attendance report: {attendance_file}")
        except Exception as e:
            logger.error(f"Error generating attendance report: {str(e)}")
        
        # Generate fees received report
        try:
            fees_received_file = generate_monthly_fees_received_excel(report_year, report_month)
            logger.info(f"Generated fees received report: {fees_received_file}")
        except Exception as e:
            logger.error(f"Error generating fees received report: {str(e)}")
        
        # Generate fees pending report
        try:
            fees_pending_file = generate_monthly_fees_pending_excel(report_year, report_month)
            logger.info(f"Generated fees pending report: {fees_pending_file}")
        except Exception as e:
            logger.error(f"Error generating fees pending report: {str(e)}")
        
        logger.info("Monthly report generation completed")
        
    except Exception as e:
        logger.error(f"Error in automatic report generation: {str(e)}")

def start_scheduler():
    """
    Start the background scheduler for automatic tasks
    """
    scheduler = BackgroundScheduler()
    
    # Schedule challan generation on 1st of every month at 00:01 AM
    scheduler.add_job(
        func=generate_monthly_challans,
        trigger=CronTrigger(day=1, hour=0, minute=1),
        id='monthly_challan_generation',
        name='Generate monthly fee challans',
        replace_existing=True
    )
    
    # Schedule monthly report generation on 1st of every month at 00:30 AM
    scheduler.add_job(
        func=generate_monthly_reports,
        trigger=CronTrigger(day=1, hour=0, minute=30),
        id='monthly_report_generation',
        name='Generate monthly Excel reports',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Scheduler started successfully. Automatic tasks scheduled.")
    
    return scheduler

def stop_scheduler(scheduler):
    """
    Stop the background scheduler
    """
    if scheduler:
        scheduler.shutdown()
        logger.info("Scheduler stopped")
