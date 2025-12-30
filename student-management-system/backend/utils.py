from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import os

def generate_student_id():
    """Generate a unique student ID"""
    from backend.models import get_db_connection
    conn = get_db_connection()
    result = conn.execute('SELECT MAX(CAST(SUBSTR(student_id, 4) AS INTEGER)) as max_id FROM students').fetchone()
    conn.close()
    
    if result['max_id']:
        next_id = result['max_id'] + 1
    else:
        next_id = 1
    
    return f"STU{next_id:03d}"

def generate_teacher_id():
    """Generate a unique teacher ID"""
    from backend.models import get_db_connection
    conn = get_db_connection()
    result = conn.execute('SELECT MAX(CAST(SUBSTR(teacher_id, 4) AS INTEGER)) as max_id FROM teachers').fetchone()
    conn.close()
    
    if result['max_id']:
        next_id = result['max_id'] + 1
    else:
        next_id = 1
    
    return f"TCH{next_id:03d}"

def generate_challan_number():
    """Generate a unique challan number"""
    from backend.models import get_db_connection
    conn = get_db_connection()
    
    # Format: CHLN-YYYYMM-XXX
    year_month = datetime.now().strftime('%Y%m')
    result = conn.execute('''
        SELECT MAX(CAST(SUBSTR(challan_number, -3) AS INTEGER)) as max_id 
        FROM fee_records 
        WHERE challan_number LIKE ?
    ''', (f'CHLN-{year_month}-%',)).fetchone()
    conn.close()
    
    if result['max_id']:
        next_id = result['max_id'] + 1
    else:
        next_id = 1
    
    return f"CHLN-{year_month}-{next_id:03d}"

def format_date(date_string, format='%Y-%m-%d'):
    """Format a date string"""
    if not date_string:
        return ''
    try:
        date_obj = datetime.strptime(date_string, format)
        return date_obj.strftime('%d %b, %Y')
    except:
        return date_string

def calculate_age(birth_date):
    """Calculate age from birth date"""
    if not birth_date:
        return 0
    try:
        birth_date_obj = datetime.strptime(birth_date, '%Y-%m-%d')
        today = datetime.now()
        age = today.year - birth_date_obj.year
        if today.month < birth_date_obj.month or (today.month == birth_date_obj.month and today.day < birth_date_obj.day):
            age -= 1
        return age
    except:
        return 0

def validate_student_data(data):
    """Validate student data"""
    errors = []
    
    required_fields = ['student_id', 'first_name', 'last_name', 'father_name', 
                      'date_of_birth', 'gender', 'address', 'class', 'section', 
                      'roll_number', 'admission_date']
    
    for field in required_fields:
        if not data.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required")
    
    return errors

def validate_teacher_data(data):
    """Validate teacher data"""
    errors = []
    
    required_fields = ['teacher_id', 'first_name', 'last_name', 'date_of_birth', 
                      'gender', 'address', 'phone', 'qualification', 'subject', 
                      'join_date', 'salary']
    
    for field in required_fields:
        if not data.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required")
    
    return errors

def generate_fee_challan_pdf(challan_data, student_data, output_path):
    """Generate a PDF fee challan"""
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=12
    )
    
    # Title
    title = Paragraph("THE NORTH STAR ACADEMY", title_style)
    elements.append(title)
    
    subtitle = Paragraph("Fee Challan", styles['Heading2'])
    elements.append(subtitle)
    elements.append(Spacer(1, 20))
    
    # Challan details
    challan_info = [
        ['Challan Number:', challan_data['challan_number']],
        ['Date:', format_date(challan_data.get('created_at', datetime.now().strftime('%Y-%m-%d')))],
        ['Due Date:', format_date(challan_data['due_date'])],
    ]
    
    challan_table = Table(challan_info, colWidths=[2*inch, 4*inch])
    challan_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1a237e')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(challan_table)
    elements.append(Spacer(1, 20))
    
    # Student details
    elements.append(Paragraph("Student Details", heading_style))
    student_info = [
        ['Student ID:', student_data['student_id'], 'Name:', f"{student_data['first_name']} {student_data['last_name']}"],
        ['Class:', student_data['class'], 'Section:', student_data['section']],
        ['Father Name:', student_data['father_name'], 'Roll No:', student_data['roll_number']],
    ]
    
    student_table = Table(student_info, colWidths=[1.5*inch, 2*inch, 1.5*inch, 2*inch])
    student_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#1a237e')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(student_table)
    elements.append(Spacer(1, 20))
    
    # Fee details
    elements.append(Paragraph("Fee Details", heading_style))
    fee_info = [
        ['Description', 'Amount'],
        [f"Fee for {challan_data['month']} {challan_data['year']}", f"Rs. {challan_data['amount']:.2f}"],
        ['', ''],
        ['Total Amount', f"Rs. {challan_data['amount']:.2f}"],
    ]
    
    fee_table = Table(fee_info, colWidths=[4*inch, 2*inch])
    fee_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e3f2fd')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e3f2fd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#1a237e')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(fee_table)
    elements.append(Spacer(1, 30))
    
    # Footer
    footer_text = Paragraph(
        "Please pay the fee by the due date. Late payments may incur additional charges.",
        styles['Normal']
    )
    elements.append(footer_text)
    elements.append(Spacer(1, 20))
    
    signature_text = Paragraph(
        "_____________________<br/>Authorized Signature",
        styles['Normal']
    )
    elements.append(signature_text)
    
    # Build PDF
    doc.build(elements)
    return output_path

def export_attendance_to_excel(attendance_records, student_info, start_date, end_date, output_path):
    """Export attendance records to Excel file"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Report"
    
    # Define styles
    title_font = Font(name='Arial', size=16, bold=True, color='1a237e')
    header_font = Font(name='Arial', size=12, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Title
    ws['A1'] = 'THE NORTH STAR ACADEMY'
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A1:F1')
    
    ws['A2'] = 'Attendance Report'
    ws['A2'].font = Font(name='Arial', size=14, bold=True)
    ws['A2'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A2:F2')
    
    # Student information
    ws['A4'] = 'Student ID:'
    ws['B4'] = student_info['student_id']
    ws['A5'] = 'Name:'
    ws['B5'] = f"{student_info['first_name']} {student_info['last_name']}"
    ws['A6'] = 'Class:'
    ws['B6'] = f"{student_info['class']} - {student_info['section']}"
    ws['D4'] = 'Period:'
    ws['E4'] = f"{format_date(start_date)} to {format_date(end_date)}"
    
    # Make labels bold
    for cell in ['A4', 'A5', 'A6', 'D4']:
        ws[cell].font = Font(name='Arial', size=11, bold=True)
    
    # Headers
    headers = ['Date', 'Day', 'Status', 'Remarks']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=8, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Data rows
    row = 9
    for record in attendance_records:
        date_obj = datetime.strptime(record['date'], '%Y-%m-%d')
        
        ws.cell(row=row, column=1, value=format_date(record['date']))
        ws.cell(row=row, column=2, value=date_obj.strftime('%A'))
        ws.cell(row=row, column=3, value=record['status'].upper())
        ws.cell(row=row, column=4, value=record['remarks'] or '')
        
        # Apply styling
        for col in range(1, 5):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(horizontal='center' if col < 4 else 'left')
            
            # Color code status
            if col == 3:
                if record['status'].lower() == 'present':
                    cell.fill = PatternFill(start_color='C8E6C9', end_color='C8E6C9', fill_type='solid')
                elif record['status'].lower() == 'absent':
                    cell.fill = PatternFill(start_color='FFCDD2', end_color='FFCDD2', fill_type='solid')
                elif record['status'].lower() == 'leave':
                    cell.fill = PatternFill(start_color='FFF9C4', end_color='FFF9C4', fill_type='solid')
        
        row += 1
    
    # Summary
    from backend.models import get_attendance_summary
    summary = get_attendance_summary(student_info['id'], start_date, end_date)
    
    row += 2
    ws.cell(row=row, column=1, value='Summary:').font = Font(name='Arial', size=12, bold=True)
    row += 1
    ws.cell(row=row, column=1, value='Total Days:')
    ws.cell(row=row, column=2, value=summary['total_days'] or 0)
    row += 1
    ws.cell(row=row, column=1, value='Present:')
    ws.cell(row=row, column=2, value=summary['present'] or 0)
    row += 1
    ws.cell(row=row, column=1, value='Absent:')
    ws.cell(row=row, column=2, value=summary['absent'] or 0)
    row += 1
    ws.cell(row=row, column=1, value='Leave:')
    ws.cell(row=row, column=2, value=summary['leave'] or 0)
    
    if summary['total_days'] and summary['total_days'] > 0:
        attendance_percentage = (summary['present'] or 0) / summary['total_days'] * 100
        row += 1
        ws.cell(row=row, column=1, value='Attendance %:')
        ws.cell(row=row, column=2, value=f"{attendance_percentage:.2f}%")
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 12
    ws.column_dimensions['D'].width = 30
    ws.column_dimensions['E'].width = 20
    ws.column_dimensions['F'].width = 15
    
    # Save workbook
    wb.save(output_path)
    return output_path

def generate_monthly_attendance_excel(year, month):
    """Generate monthly attendance report for all classes"""
    from backend.models import get_db_connection
    
    conn = get_db_connection()
    
    # Get all classes
    classes = conn.execute('SELECT DISTINCT class FROM students WHERE status = "active" ORDER BY class').fetchall()
    
    # Create reports folder if it doesn't exist
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports', 'attendance')
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"Attendance_{datetime(year, month, 1).strftime('%B_%Y')}.xlsx"
    output_path = os.path.join(reports_dir, filename)
    
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet
    
    # Define styles
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Create a sheet for each class
    for class_row in classes:
        class_name = class_row['class']
        ws = wb.create_sheet(title=class_name)
        
        # Title
        ws['A1'] = 'THE NORTH STAR ACADEMY'
        ws['A1'].font = Font(name='Arial', size=14, bold=True, color='1a237e')
        ws['A1'].alignment = Alignment(horizontal='center')
        
        ws['A2'] = f'Attendance Report - {datetime(year, month, 1).strftime("%B %Y")}'
        ws['A2'].font = Font(name='Arial', size=12, bold=True)
        ws['A2'].alignment = Alignment(horizontal='center')
        
        ws['A3'] = f'Class: {class_name}'
        ws['A3'].font = Font(name='Arial', size=11, bold=True)
        
        # Get students in this class
        students = conn.execute('''
            SELECT * FROM students 
            WHERE class = ? AND status = "active"
            ORDER BY roll_number
        ''', (class_name,)).fetchall()
        
        if not students:
            continue
        
        # Calculate date range for the month
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(days=1)
        
        # Headers
        headers = ['Roll No', 'Student ID', 'Name', 'Present', 'Absent', 'Leave', 'Total Days', 'Percentage']
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=5, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        # Data rows
        row = 6
        for student in students:
            # Get attendance summary for this student
            summary = conn.execute('''
                SELECT 
                    COUNT(*) as total_days,
                    SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present,
                    SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) as absent,
                    SUM(CASE WHEN status = 'leave' THEN 1 ELSE 0 END) as leave
                FROM student_attendance
                WHERE student_id = ? AND date BETWEEN ? AND ?
            ''', (student['id'], start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))).fetchone()
            
            present = summary['present'] or 0
            absent = summary['absent'] or 0
            leave = summary['leave'] or 0
            total = summary['total_days'] or 0
            percentage = (present / total * 100) if total > 0 else 0
            
            ws.cell(row=row, column=1, value=student['roll_number'])
            ws.cell(row=row, column=2, value=student['student_id'])
            ws.cell(row=row, column=3, value=f"{student['first_name']} {student['last_name']}")
            ws.cell(row=row, column=4, value=present)
            ws.cell(row=row, column=5, value=absent)
            ws.cell(row=row, column=6, value=leave)
            ws.cell(row=row, column=7, value=total)
            ws.cell(row=row, column=8, value=f"{percentage:.2f}%")
            
            # Apply styling
            for col in range(1, 9):
                cell = ws.cell(row=row, column=col)
                cell.border = border
                cell.alignment = Alignment(horizontal='center' if col != 3 else 'left')
            
            row += 1
        
        # Merge title cells
        ws.merge_cells(f'A1:{chr(65+len(headers)-1)}1')
        ws.merge_cells(f'A2:{chr(65+len(headers)-1)}2')
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 10
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 10
        ws.column_dimensions['G'].width = 12
        ws.column_dimensions['H'].width = 12
    
    conn.close()
    wb.save(output_path)
    return output_path

def generate_monthly_fees_received_excel(year, month):
    """Generate monthly fees received report"""
    from backend.models import get_db_connection
    
    conn = get_db_connection()
    
    # Create reports folder if it doesn't exist
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports', 'fees_received')
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"Fees_Received_{datetime(year, month, 1).strftime('%B_%Y')}.xlsx"
    output_path = os.path.join(reports_dir, filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Fees Received"
    
    # Define styles
    title_font = Font(name='Arial', size=16, bold=True, color='1a237e')
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Title
    ws['A1'] = 'THE NORTH STAR ACADEMY'
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A1:H1')
    
    ws['A2'] = f'Fees Received - {datetime(year, month, 1).strftime("%B %Y")}'
    ws['A2'].font = Font(name='Arial', size=14, bold=True)
    ws['A2'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A2:H2')
    
    # Get paid fees for the month
    month_name = datetime(year, month, 1).strftime('%B')
    records = conn.execute('''
        SELECT fr.*, s.student_id, s.first_name, s.last_name, s.class, s.section, s.roll_number
        FROM fee_records fr
        JOIN students s ON fr.student_id = s.id
        WHERE fr.status = 'paid' AND fr.month = ? AND fr.year = ?
        ORDER BY s.class, s.section, s.roll_number
    ''', (month_name, str(year))).fetchall()
    
    # Headers
    headers = ['Student ID', 'Name', 'Class', 'Section', 'Challan No', 'Amount', 'Payment Date', 'Payment Method']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Data rows
    row = 5
    total_amount = 0
    for record in records:
        ws.cell(row=row, column=1, value=record['student_id'])
        ws.cell(row=row, column=2, value=f"{record['first_name']} {record['last_name']}")
        ws.cell(row=row, column=3, value=record['class'])
        ws.cell(row=row, column=4, value=record['section'])
        ws.cell(row=row, column=5, value=record['challan_number'])
        ws.cell(row=row, column=6, value=record['amount'])
        ws.cell(row=row, column=7, value=format_date(record['payment_date']))
        ws.cell(row=row, column=8, value=record['payment_method'] or 'Cash')
        
        total_amount += record['amount']
        
        # Apply styling
        for col in range(1, 9):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(horizontal='center' if col != 2 else 'left')
        
        row += 1
    
    # Total row
    row += 1
    ws.cell(row=row, column=5, value='TOTAL:').font = Font(name='Arial', size=11, bold=True)
    ws.cell(row=row, column=6, value=total_amount).font = Font(name='Arial', size=11, bold=True)
    ws.cell(row=row, column=5).alignment = Alignment(horizontal='right')
    ws.cell(row=row, column=6).alignment = Alignment(horizontal='center')
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 15
    ws.column_dimensions['H'].width = 15
    
    conn.close()
    wb.save(output_path)
    return output_path

def generate_monthly_fees_pending_excel(year, month):
    """Generate monthly fees pending report"""
    from backend.models import get_db_connection
    
    conn = get_db_connection()
    
    # Create reports folder if it doesn't exist
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports', 'fees_pending')
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"Fees_Pending_{datetime(year, month, 1).strftime('%B_%Y')}.xlsx"
    output_path = os.path.join(reports_dir, filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Fees Pending"
    
    # Define styles
    title_font = Font(name='Arial', size=16, bold=True, color='1a237e')
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Title
    ws['A1'] = 'THE NORTH STAR ACADEMY'
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A1:H1')
    
    ws['A2'] = f'Fees Pending - {datetime(year, month, 1).strftime("%B %Y")}'
    ws['A2'].font = Font(name='Arial', size=14, bold=True)
    ws['A2'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A2:H2')
    
    # Get pending fees for the month
    month_name = datetime(year, month, 1).strftime('%B')
    records = conn.execute('''
        SELECT fr.*, s.student_id, s.first_name, s.last_name, s.class, s.section, s.roll_number, s.phone
        FROM fee_records fr
        JOIN students s ON fr.student_id = s.id
        WHERE fr.status = 'pending' AND fr.month = ? AND fr.year = ?
        ORDER BY s.class, s.section, s.roll_number
    ''', (month_name, str(year))).fetchall()
    
    # Headers
    headers = ['Student ID', 'Name', 'Class', 'Section', 'Challan No', 'Amount', 'Due Date', 'Phone']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Data rows
    row = 5
    total_pending = 0
    for record in records:
        ws.cell(row=row, column=1, value=record['student_id'])
        ws.cell(row=row, column=2, value=f"{record['first_name']} {record['last_name']}")
        ws.cell(row=row, column=3, value=record['class'])
        ws.cell(row=row, column=4, value=record['section'])
        ws.cell(row=row, column=5, value=record['challan_number'])
        ws.cell(row=row, column=6, value=record['amount'])
        ws.cell(row=row, column=7, value=format_date(record['due_date']))
        ws.cell(row=row, column=8, value=record['phone'] or 'N/A')
        
        total_pending += record['amount']
        
        # Apply styling
        for col in range(1, 9):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(horizontal='center' if col != 2 else 'left')
            
            # Highlight overdue (simple red background)
            if col == 7:
                try:
                    due_date = datetime.strptime(record['due_date'], '%Y-%m-%d')
                    if due_date < datetime.now():
                        cell.fill = PatternFill(start_color='FFCDD2', end_color='FFCDD2', fill_type='solid')
                except:
                    pass
        
        row += 1
    
    # Total row
    row += 1
    ws.cell(row=row, column=5, value='TOTAL PENDING:').font = Font(name='Arial', size=11, bold=True)
    ws.cell(row=row, column=6, value=total_pending).font = Font(name='Arial', size=11, bold=True)
    ws.cell(row=row, column=5).alignment = Alignment(horizontal='right')
    ws.cell(row=row, column=6).alignment = Alignment(horizontal='center')
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 15
    ws.column_dimensions['H'].width = 15
    
    conn.close()
    wb.save(output_path)
    return output_path

def generate_teacher_attendance_excel(year, month):
    """Generate monthly teacher attendance report"""
    from backend.models import get_db_connection
    import calendar
    
    conn = get_db_connection()
    
    # Create reports folder if it doesn't exist
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports', 'teacher_attendance')
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"Teacher_Attendance_{datetime(year, month, 1).strftime('%B_%Y')}.xlsx"
    output_path = os.path.join(reports_dir, filename)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Teacher Attendance"
    
    # Define styles
    title_font = Font(name='Arial', size=16, bold=True, color='1a237e')
    header_font = Font(name='Arial', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
    present_fill = PatternFill(start_color='C8E6C9', end_color='C8E6C9', fill_type='solid')
    absent_fill = PatternFill(start_color='FFCDD2', end_color='FFCDD2', fill_type='solid')
    leave_fill = PatternFill(start_color='FFE082', end_color='FFE082', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Title
    ws['A1'] = 'THE NORTHSTAR ACADEMY'
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A1:AH1')
    
    ws['A2'] = f'Teacher Attendance - {datetime(year, month, 1).strftime("%B %Y")}'
    ws['A2'].font = Font(name='Arial', size=14, bold=True)
    ws['A2'].alignment = Alignment(horizontal='center')
    ws.merge_cells('A2:AH2')
    
    # Get all teachers
    teachers = conn.execute('SELECT * FROM teachers WHERE status = "active" ORDER BY first_name').fetchall()
    
    # Get number of days in month
    num_days = calendar.monthrange(year, month)[1]
    
    # Headers
    headers = ['Teacher ID', 'Name', 'Subject']
    for day in range(1, num_days + 1):
        headers.append(str(day))
    headers.extend(['Present', 'Absent', 'Leave'])
    
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Data rows
    row = 5
    for teacher in teachers:
        ws.cell(row=row, column=1, value=teacher['teacher_id'])
        ws.cell(row=row, column=2, value=f"{teacher['first_name']} {teacher['last_name']}")
        ws.cell(row=row, column=3, value=teacher['subject'])
        
        present_count = 0
        absent_count = 0
        leave_count = 0
        
        # Get attendance for each day
        for day in range(1, num_days + 1):
            col = 3 + day
            date = f"{year}-{month:02d}-{day:02d}"
            
            attendance = conn.execute('''
                SELECT status FROM teacher_attendance
                WHERE teacher_id = ? AND date = ?
            ''', (teacher['id'], date)).fetchone()
            
            cell = ws.cell(row=row, column=col)
            if attendance:
                status = attendance['status']
                if status == 'present':
                    cell.value = 'P'
                    cell.fill = present_fill
                    present_count += 1
                elif status == 'absent':
                    cell.value = 'A'
                    cell.fill = absent_fill
                    absent_count += 1
                elif status == 'leave':
                    cell.value = 'L'
                    cell.fill = leave_fill
                    leave_count += 1
            else:
                cell.value = '-'
            
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        # Summary columns
        ws.cell(row=row, column=3 + num_days + 1, value=present_count).alignment = Alignment(horizontal='center')
        ws.cell(row=row, column=3 + num_days + 2, value=absent_count).alignment = Alignment(horizontal='center')
        ws.cell(row=row, column=3 + num_days + 3, value=leave_count).alignment = Alignment(horizontal='center')
        
        # Apply styling to non-day columns
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = border
            ws.cell(row=row, column=col).alignment = Alignment(horizontal='left' if col == 2 else 'center')
        
        for col in range(3 + num_days + 1, 3 + num_days + 4):
            ws.cell(row=row, column=col).border = border
            ws.cell(row=row, column=col).font = Font(bold=True)
        
        row += 1
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 15
    for day in range(1, num_days + 1):
        ws.column_dimensions[chr(67 + day)].width = 4
    
    conn.close()
    wb.save(output_path)
    return output_path
