from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from backend.auth import authenticate_admin, login_required, get_current_admin, change_password, update_admin_profile
from backend import models
from backend.utils import *
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import os

# Create blueprint
bp = Blueprint('main', __name__)

# Login & Authentication Routes
@bp.route('/')
def index():
    if 'admin_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        admin = authenticate_admin(username, password)
        if admin:
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            session['admin_name'] = admin['full_name']
            flash('Login successful!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    # Get school settings for login page
    school_settings = models.get_school_settings()
    school_name = school_settings['school_name'] if school_settings else 'The NorthStar Academy'
    school_logo = school_settings['school_logo'] if school_settings else None
    
    return render_template('login.html', school_name=school_name, school_logo=school_logo)

@bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('main.login'))

@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password_route():
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
        elif change_password(session['admin_id'], old_password, new_password):
            flash('Password changed successfully', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid old password', 'error')
    
    return render_template('change_password.html')

@bp.route('/admin/profile', methods=['GET', 'POST'])
@login_required
def admin_profile():
    admin = get_current_admin()
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        photo = request.files.get('photo')
        
        photo_path = None
        if photo and photo.filename:
            # Validate file type and size
            allowed_extensions = {'png', 'jpg', 'jpeg'}
            filename = secure_filename(photo.filename)
            
            if '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                # Create uploads directory if it doesn't exist
                upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save file with unique name
                photo_filename = f"admin_{session['admin_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{filename.rsplit('.', 1)[1].lower()}"
                photo_path = photo_filename
                photo.save(os.path.join(upload_dir, photo_filename))
            else:
                flash('Invalid file type. Please upload a JPG or PNG image.', 'error')
                return redirect(url_for('main.admin_profile'))
        
        try:
            update_admin_profile(session['admin_id'], full_name, email, photo_path)
            session['admin_name'] = full_name
            flash('Profile updated successfully', 'success')
            return redirect(url_for('main.admin_profile'))
        except Exception as e:
            flash(f'Error updating profile: {str(e)}', 'error')
    
    return render_template('admin_profile.html', admin=admin)

# Dashboard Route
@bp.route('/dashboard')
@login_required
def dashboard():
    # Get statistics
    students = models.get_all_students()
    teachers = models.get_all_teachers()
    pending_fees = models.get_pending_fees()
    students_on_leave = models.get_students_on_leave()
    
    stats = {
        'total_students': len(students),
        'total_teachers': len(teachers),
        'pending_fees_count': len(pending_fees),
        'pending_fees_amount': sum(fee['amount'] for fee in pending_fees),
        'students_on_leave_count': len(students_on_leave)
    }
    
    # Get school settings
    school_settings = models.get_school_settings()
    school_name = school_settings['school_name'] if school_settings else 'The NorthStar Academy'
    academic_year = school_settings['academic_year'] if school_settings else '2024-25'
    school_logo = school_settings['school_logo'] if school_settings else None
    
    # Get upcoming events
    upcoming_events = models.get_upcoming_events(limit=5)
    
    # Calendar data
    import calendar
    now = datetime.now()
    cal = calendar.monthcalendar(now.year, now.month)
    calendar_days = []
    for week in cal:
        for day in week:
            calendar_days.append(day if day != 0 else None)
    
    return render_template('dashboard.html', 
                         stats=stats, 
                         admin=get_current_admin(),
                         school_name=school_name,
                         academic_year=academic_year,
                         school_logo=school_logo,
                         upcoming_events=upcoming_events,
                         current_month=now.strftime('%B'),
                         current_year=now.year,
                         current_day=now.day,
                         current_day_name=now.strftime('%A'),
                         current_date_formatted=now.strftime('%b, %d'),
                         calendar_days=calendar_days)

# Student Routes
@bp.route('/students')
@login_required
def students():
    search_query = request.args.get('search', '')
    if search_query:
        students_list = models.search_students(search_query)
    else:
        students_list = models.get_all_students()
    
    return render_template('students.html', students=students_list, search=search_query, admin=get_current_admin())

@bp.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        data = {
            'student_id': request.form.get('student_id') or generate_student_id(),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'father_name': request.form.get('father_name'),
            'date_of_birth': request.form.get('date_of_birth'),
            'gender': request.form.get('gender'),
            'address': request.form.get('address'),
            'phone': request.form.get('phone'),
            'email': request.form.get('email'),
            'class': request.form.get('class'),
            'section': request.form.get('section'),
            'roll_number': request.form.get('roll_number'),
            'admission_date': request.form.get('admission_date'),
            'status': 'active'
        }
        
        errors = validate_student_data(data)
        if errors:
            for error in errors:
                flash(error, 'error')
        else:
            try:
                models.create_student(data)
                flash('Student added successfully', 'success')
                return redirect(url_for('main.students'))
            except Exception as e:
                flash(f'Error adding student: {str(e)}', 'error')
    
    next_student_id = generate_student_id()
    return render_template('add_student.html', next_student_id=next_student_id, admin=get_current_admin())

@bp.route('/students/<int:student_id>')
@login_required
def view_student(student_id):
    student = models.get_student_by_id(student_id)
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('main.students'))
    
    # Get fee records
    fee_records = models.get_student_fee_records(student_id)
    
    # Get attendance summary (last 30 days)
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    attendance = models.get_attendance_summary(student_id, start_date, end_date)
    
    return render_template('view_student.html', student=student, fee_records=fee_records, 
                         attendance=attendance, calculate_age=calculate_age, format_date=format_date)

@bp.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    student = models.get_student_by_id(student_id)
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('main.students'))
    
    if request.method == 'POST':
        data = {
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'father_name': request.form.get('father_name'),
            'date_of_birth': request.form.get('date_of_birth'),
            'gender': request.form.get('gender'),
            'address': request.form.get('address'),
            'phone': request.form.get('phone'),
            'email': request.form.get('email'),
            'class': request.form.get('class'),
            'section': request.form.get('section'),
            'roll_number': request.form.get('roll_number'),
            'status': request.form.get('status', 'active')
        }
        
        try:
            models.update_student(student_id, data)
            flash('Student updated successfully', 'success')
            return redirect(url_for('main.view_student', student_id=student_id))
        except Exception as e:
            flash(f'Error updating student: {str(e)}', 'error')
    
    return render_template('edit_student.html', student=student)

@bp.route('/students/<int:student_id>/delete', methods=['POST'])
@login_required
def delete_student_route(student_id):
    try:
        models.delete_student(student_id)
        flash('Student deleted successfully', 'success')
    except Exception as e:
        flash(f'Error deleting student: {str(e)}', 'error')
    
    return redirect(url_for('main.students'))

# Teacher Routes
@bp.route('/teachers')
@login_required
def teachers():
    teachers_list = models.get_all_teachers()
    return render_template('teachers.html', teachers=teachers_list)

@bp.route('/teachers/add', methods=['GET', 'POST'])
@login_required
def add_teacher():
    if request.method == 'POST':
        data = {
            'teacher_id': request.form.get('teacher_id') or generate_teacher_id(),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'date_of_birth': request.form.get('date_of_birth'),
            'gender': request.form.get('gender'),
            'address': request.form.get('address'),
            'phone': request.form.get('phone'),
            'email': request.form.get('email'),
            'qualification': request.form.get('qualification'),
            'subject': request.form.get('subject'),
            'join_date': request.form.get('join_date'),
            'salary': request.form.get('salary'),
            'status': 'active'
        }
        
        errors = validate_teacher_data(data)
        if errors:
            for error in errors:
                flash(error, 'error')
        else:
            try:
                models.create_teacher(data)
                flash('Teacher added successfully', 'success')
                return redirect(url_for('main.teachers'))
            except Exception as e:
                flash(f'Error adding teacher: {str(e)}', 'error')
    
    next_teacher_id = generate_teacher_id()
    return render_template('add_teacher.html', next_teacher_id=next_teacher_id)

@bp.route('/teachers/<int:teacher_id>')
@login_required
def view_teacher(teacher_id):
    teacher = models.get_teacher_by_id(teacher_id)
    if not teacher:
        flash('Teacher not found', 'error')
        return redirect(url_for('main.teachers'))
    
    return render_template('view_teacher.html', teacher=teacher, 
                         calculate_age=calculate_age, format_date=format_date)

@bp.route('/teachers/<int:teacher_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_teacher(teacher_id):
    teacher = models.get_teacher_by_id(teacher_id)
    if not teacher:
        flash('Teacher not found', 'error')
        return redirect(url_for('main.teachers'))
    
    if request.method == 'POST':
        data = {
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'date_of_birth': request.form.get('date_of_birth'),
            'gender': request.form.get('gender'),
            'address': request.form.get('address'),
            'phone': request.form.get('phone'),
            'email': request.form.get('email'),
            'qualification': request.form.get('qualification'),
            'subject': request.form.get('subject'),
            'salary': request.form.get('salary'),
            'status': request.form.get('status', 'active')
        }
        
        try:
            models.update_teacher(teacher_id, data)
            flash('Teacher updated successfully', 'success')
            return redirect(url_for('main.view_teacher', teacher_id=teacher_id))
        except Exception as e:
            flash(f'Error updating teacher: {str(e)}', 'error')
    
    return render_template('edit_teacher.html', teacher=teacher)

@bp.route('/teachers/<int:teacher_id>/delete', methods=['POST'])
@login_required
def delete_teacher_route(teacher_id):
    try:
        models.delete_teacher(teacher_id)
        flash('Teacher deleted successfully', 'success')
    except Exception as e:
        flash(f'Error deleting teacher: {str(e)}', 'error')
    
    return redirect(url_for('main.teachers'))

# Fee Management Routes
@bp.route('/fees')
@login_required
def fees():
    pending_fees = models.get_pending_fees()
    return render_template('fees.html', fees=pending_fees, admin=get_current_admin())

@bp.route('/fees/structure', methods=['GET'])
@login_required
def fee_structure():
    fee_structures = models.get_fee_structure()
    return render_template('fee_structure.html', fee_structures=fee_structures, admin=get_current_admin())

@bp.route('/fees/structure/update', methods=['POST'])
@login_required
def update_fee_structure():
    class_name = request.form.get('class')
    monthly_fee = float(request.form.get('monthly_fee'))
    admission_fee = float(request.form.get('admission_fee'))
    exam_fee = float(request.form.get('exam_fee'))
    
    try:
        # Set annual_fee to 0 since we're not using it
        models.update_fee_structure(class_name, monthly_fee, admission_fee, 0, exam_fee)
        flash(f'Fee structure for {class_name} updated successfully', 'success')
    except Exception as e:
        flash(f'Error updating fee structure: {str(e)}', 'error')
    
    return redirect(url_for('main.fee_structure'))

@bp.route('/fees/paid')
@login_required
def paid_fees():
    paid_fees_list = models.get_paid_fees_by_class()
    return render_template('paid_fees.html', paid_fees=paid_fees_list, admin=get_current_admin())

@bp.route('/fees/generate', methods=['GET', 'POST'])
@login_required
def generate_fee():
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        month = request.form.get('month')
        year = request.form.get('year')
        
        student = models.get_student_by_id(student_id)
        if not student:
            flash('Student not found', 'error')
            return redirect(url_for('main.generate_fee'))
        
        # Get fee structure for student's class
        fee_structure = models.get_fee_structure_by_class(student['class'])
        if not fee_structure:
            flash('Fee structure not found for this class', 'error')
            return redirect(url_for('main.generate_fee'))
        
        # Calculate due date (10th of next month)
        due_date = datetime(int(year), int(month), 10) + timedelta(days=30)
        due_date = due_date.strftime('%Y-%m-%d')
        
        data = {
            'challan_number': generate_challan_number(),
            'student_id': student_id,
            'month': datetime(2000, int(month), 1).strftime('%B'),
            'year': year,
            'amount': fee_structure['monthly_fee'],
            'due_date': due_date
        }
        
        try:
            models.create_fee_record(data)
            flash('Fee challan generated successfully', 'success')
            return redirect(url_for('main.fees'))
        except Exception as e:
            flash(f'Error generating fee: {str(e)}', 'error')
    
    students = models.get_all_students()
    return render_template('generate_fee.html', students=students)

@bp.route('/fees/<int:fee_id>/pay', methods=['POST'])
@login_required
def pay_fee(fee_id):
    payment_method = request.form.get('payment_method', 'cash')
    payment_date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        models.update_fee_payment(fee_id, payment_date, payment_method)
        flash('Payment recorded successfully', 'success')
    except Exception as e:
        flash(f'Error recording payment: {str(e)}', 'error')
    
    return redirect(url_for('main.fees'))

@bp.route('/fees/generate-monthly', methods=['POST'])
@login_required
def generate_monthly_challans_manual():
    """Manually trigger monthly challan generation for all students"""
    try:
        from backend.scheduler import generate_monthly_challans
        generate_monthly_challans()
        flash('Monthly challans generated successfully for all students', 'success')
    except Exception as e:
        flash(f'Error generating challans: {str(e)}', 'error')
    
    return redirect(url_for('main.fees'))

@bp.route('/fees/<int:fee_id>/download')
@login_required
def download_challan(fee_id):
    from backend.models import get_db_connection
    conn = get_db_connection()
    
    # Get fee record with student details
    fee = conn.execute('''
        SELECT fr.*, s.* 
        FROM fee_records fr
        JOIN students s ON fr.student_id = s.id
        WHERE fr.id = ?
    ''', (fee_id,)).fetchone()
    conn.close()
    
    if not fee:
        flash('Fee record not found', 'error')
        return redirect(url_for('main.fees'))
    
    # Generate PDF
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'challans')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, f"{fee['challan_number']}.pdf")
    
    challan_data = dict(fee)
    student_data = dict(fee)
    
    generate_fee_challan_pdf(challan_data, student_data, output_path)
    
    return send_file(output_path, as_attachment=True, 
                    download_name=f"{fee['challan_number']}.pdf")

# Attendance Routes
@bp.route('/attendance')
@login_required
def attendance():
    from backend.models import get_db_connection
    conn = get_db_connection()
    classes = conn.execute('SELECT DISTINCT class FROM students WHERE status = "active" ORDER BY class').fetchall()
    conn.close()
    
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('attendance.html', classes=classes, today=today)

@bp.route('/attendance/mark', methods=['GET', 'POST'])
@login_required
def mark_attendance():
    if request.method == 'POST':
        date = request.form.get('date')
        class_name = request.form.get('class')
        attendance_data = request.form.to_dict()
        
        # Process attendance
        for key, value in attendance_data.items():
            if key.startswith('status_'):
                student_id = key.split('_')[1]
                status = value
                remarks = attendance_data.get(f'remarks_{student_id}', '')
                
                try:
                    models.mark_student_attendance(student_id, date, status, remarks)
                except Exception as e:
                    flash(f'Error marking attendance: {str(e)}', 'error')
                    break
        else:
            flash('Attendance marked successfully', 'success')
            return redirect(url_for('main.attendance'))
    
    # Get classes for dropdown
    from backend.models import get_db_connection
    conn = get_db_connection()
    classes = conn.execute('SELECT DISTINCT class FROM students WHERE status = "active" ORDER BY class').fetchall()
    conn.close()
    
    # Get students if class is selected
    selected_class = request.args.get('class')
    selected_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    students = []
    
    if selected_class:
        students = models.get_class_attendance(selected_class, selected_date)
    
    return render_template('mark_attendance.html', classes=classes, 
                         selected_class=selected_class, selected_date=selected_date,
                         students=students)

@bp.route('/attendance/report')
@login_required
def attendance_report():
    student_id = request.args.get('student_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if student_id and start_date and end_date:
        student = models.get_student_by_id(student_id)
        attendance = models.get_student_attendance(student_id, start_date, end_date)
        summary = models.get_attendance_summary(student_id, start_date, end_date)
        
        return render_template('attendance_report.html', student=student, 
                             attendance=attendance, summary=summary,
                             start_date=start_date, end_date=end_date)
    
    students = models.get_all_students()
    return render_template('attendance_report.html', students=students)

@bp.route('/attendance/export-excel')
@login_required
def export_attendance_excel():
    student_id = request.args.get('student_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not student_id or not start_date or not end_date:
        flash('Missing parameters for export', 'error')
        return redirect(url_for('main.attendance_report'))
    
    student = models.get_student_by_id(student_id)
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('main.attendance_report'))
    
    attendance = models.get_student_attendance(student_id, start_date, end_date)
    
    # Generate Excel file
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'exports')
    os.makedirs(output_dir, exist_ok=True)
    
    filename = f"attendance_{student['student_id']}_{start_date}_to_{end_date}.xlsx"
    output_path = os.path.join(output_dir, filename)
    
    from backend.utils import export_attendance_to_excel
    export_attendance_to_excel(attendance, dict(student), start_date, end_date, output_path)
    
    return send_file(output_path, as_attachment=True, download_name=filename)

@bp.route('/attendance/export-class', methods=['GET', 'POST'])
@login_required
def export_class_attendance():
    """Export monthly attendance report for all classes"""
    if request.method == 'POST':
        month = int(request.form.get('month'))
        year = int(request.form.get('year'))
        
        try:
            from backend.utils import generate_monthly_attendance_excel
            output_path = generate_monthly_attendance_excel(year, month)
            
            filename = os.path.basename(output_path)
            flash(f'Attendance report generated successfully: {filename}', 'success')
            return send_file(output_path, as_attachment=True, download_name=filename)
        except Exception as e:
            flash(f'Error generating report: {str(e)}', 'error')
            return redirect(url_for('main.export_class_attendance'))
    
    # GET request - show form
    now = datetime.now()
    return render_template('export_attendance.html', 
                         current_month=now.month, 
                         current_year=now.year)

@bp.route('/fees/export-received', methods=['GET', 'POST'])
@login_required
def export_fees_received():
    """Export monthly fees received report"""
    if request.method == 'POST':
        month = int(request.form.get('month'))
        year = int(request.form.get('year'))
        
        try:
            from backend.utils import generate_monthly_fees_received_excel
            output_path = generate_monthly_fees_received_excel(year, month)
            
            filename = os.path.basename(output_path)
            flash(f'Fees received report generated successfully: {filename}', 'success')
            return send_file(output_path, as_attachment=True, download_name=filename)
        except Exception as e:
            flash(f'Error generating report: {str(e)}', 'error')
            return redirect(url_for('main.export_fees_received'))
    
    # GET request - show form
    now = datetime.now()
    return render_template('export_fees.html', 
                         report_type='received',
                         current_month=now.month, 
                         current_year=now.year)

@bp.route('/fees/export-pending', methods=['GET', 'POST'])
@login_required
def export_fees_pending():
    """Export monthly fees pending report"""
    if request.method == 'POST':
        month = int(request.form.get('month'))
        year = int(request.form.get('year'))
        
        try:
            from backend.utils import generate_monthly_fees_pending_excel
            output_path = generate_monthly_fees_pending_excel(year, month)
            
            filename = os.path.basename(output_path)
            flash(f'Fees pending report generated successfully: {filename}', 'success')
            return send_file(output_path, as_attachment=True, download_name=filename)
        except Exception as e:
            flash(f'Error generating report: {str(e)}', 'error')
            return redirect(url_for('main.export_fees_pending'))
    
    # GET request - show form
    now = datetime.now()
    return render_template('export_fees.html', 
                         report_type='pending',
                         current_month=now.month, 
                         current_year=now.year)

# School Settings Routes
@bp.route('/admin/settings', methods=['GET', 'POST'])
@login_required
def admin_settings():
    """Admin and school settings page"""
    from backend.auth import change_username
    admin = get_current_admin()
    school_settings = models.get_school_settings()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'change_username':
            new_username = request.form.get('new_username')
            if change_username(session['admin_id'], new_username):
                session['admin_username'] = new_username
                flash('Username changed successfully', 'success')
            else:
                flash('Username already exists or invalid', 'error')
        
        elif action == 'update_school':
            school_name = request.form.get('school_name')
            academic_year = request.form.get('academic_year')
            school_logo = request.files.get('school_logo')
            
            logo_path = None
            if school_logo and school_logo.filename:
                allowed_extensions = {'png', 'jpg', 'jpeg'}
                filename = secure_filename(school_logo.filename)
                
                if '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    logo_filename = f"school_logo_{datetime.now().strftime('%Y%m%d%H%M%S')}.{filename.rsplit('.', 1)[1].lower()}"
                    logo_path = logo_filename
                    school_logo.save(os.path.join(upload_dir, logo_filename))
            
            try:
                models.update_school_settings(school_name, academic_year, logo_path)
                flash('School settings updated successfully', 'success')
            except Exception as e:
                flash(f'Error updating settings: {str(e)}', 'error')
        
        return redirect(url_for('main.admin_settings'))
    
    return render_template('admin_settings.html', admin=admin, school_settings=school_settings)

# Timetable Routes
@bp.route('/timetable')
@login_required
def timetable():
    """Timetable management page"""
    selected_class = request.args.get('class', 'Nursery')
    
    # Get all classes
    from backend.models import get_db_connection
    conn = get_db_connection()
    classes = conn.execute('SELECT DISTINCT class FROM students WHERE status = "active" ORDER BY class').fetchall()
    conn.close()
    
    # Get timetable for selected class
    timetable_data = models.get_timetable_by_class(selected_class)
    
    # Organize timetable by day and period
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    periods = list(range(1, 9))  # 8 periods
    
    timetable_grid = {}
    for day in days:
        timetable_grid[day] = {}
        for period in periods:
            timetable_grid[day][period] = None
    
    for entry in timetable_data:
        day = entry['day_of_week']
        period = entry['period_number']
        if day in timetable_grid and period in timetable_grid[day]:
            timetable_grid[day][period] = entry
    
    return render_template('timetable.html', 
                         timetable=timetable_grid, 
                         days=days, 
                         periods=periods,
                         classes=classes,
                         selected_class=selected_class,
                         admin=get_current_admin())

@bp.route('/timetable/add', methods=['GET', 'POST'])
@login_required
def add_timetable_entry():
    """Add a new timetable entry"""
    if request.method == 'POST':
        data = {
            'class': request.form.get('class'),
            'day_of_week': request.form.get('day_of_week'),
            'period_number': int(request.form.get('period_number')),
            'subject': request.form.get('subject'),
            'teacher_id': request.form.get('teacher_id') if request.form.get('teacher_id') else None,
            'start_time': request.form.get('start_time'),
            'end_time': request.form.get('end_time'),
            'room_number': request.form.get('room_number')
        }
        
        entry_id = models.create_timetable_entry(data)
        if entry_id:
            flash('Timetable entry added successfully', 'success')
        else:
            flash('Entry already exists for this class, day, and period', 'error')
        
        return redirect(url_for('main.timetable', **{'class': data['class']}))
    
    # Get classes and teachers for form
    from backend.models import get_db_connection
    conn = get_db_connection()
    classes = conn.execute('SELECT DISTINCT class FROM students WHERE status = "active" ORDER BY class').fetchall()
    conn.close()
    teachers = models.get_all_teachers()
    
    return render_template('add_timetable.html', classes=classes, teachers=teachers, admin=get_current_admin())

@bp.route('/timetable/<int:entry_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_timetable_entry(entry_id):
    """Edit a timetable entry"""
    conn = models.get_db_connection()
    entry = conn.execute('SELECT * FROM timetable WHERE id = ?', (entry_id,)).fetchone()
    conn.close()
    
    if not entry:
        flash('Timetable entry not found', 'error')
        return redirect(url_for('main.timetable'))
    
    if request.method == 'POST':
        data = {
            'subject': request.form.get('subject'),
            'teacher_id': request.form.get('teacher_id') if request.form.get('teacher_id') else None,
            'start_time': request.form.get('start_time'),
            'end_time': request.form.get('end_time'),
            'room_number': request.form.get('room_number')
        }
        
        models.update_timetable_entry(entry_id, data)
        flash('Timetable entry updated successfully', 'success')
        return redirect(url_for('main.timetable', **{'class': entry['class']}))
    
    teachers = models.get_all_teachers()
    return render_template('edit_timetable.html', entry=entry, teachers=teachers, admin=get_current_admin())

@bp.route('/timetable/<int:entry_id>/delete', methods=['POST'])
@login_required
def delete_timetable_entry(entry_id):
    """Delete a timetable entry"""
    try:
        models.delete_timetable_entry(entry_id)
        flash('Timetable entry deleted successfully', 'success')
    except Exception as e:
        flash(f'Error deleting entry: {str(e)}', 'error')
    
    return redirect(url_for('main.timetable'))

@bp.route('/timetable/print')
@login_required
def print_timetable():
    """Print timetable view"""
    selected_class = request.args.get('class', 'Nursery')
    timetable_data = models.get_timetable_by_class(selected_class)
    
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    periods = list(range(1, 9))
    
    timetable_grid = {}
    for day in days:
        timetable_grid[day] = {}
        for period in periods:
            timetable_grid[day][period] = None
    
    for entry in timetable_data:
        day = entry['day_of_week']
        period = entry['period_number']
        if day in timetable_grid and period in timetable_grid[day]:
            timetable_grid[day][period] = entry
    
    school_settings = models.get_school_settings()
    
    return render_template('print_timetable.html', 
                         timetable=timetable_grid, 
                         days=days, 
                         periods=periods,
                         selected_class=selected_class,
                         school_settings=school_settings)

@bp.route('/api/teachers-by-subject/<subject>')
@login_required
def get_teachers_by_subject_api(subject):
    """API endpoint to get teachers by subject"""
    teachers = models.get_teachers_by_subject(subject)
    return jsonify([{'id': t['id'], 'name': f"{t['first_name']} {t['last_name']}"} for t in teachers])

# Events Routes
@bp.route('/events', methods=['GET', 'POST'])
@login_required
def events():
    """Events management page"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        event_date = request.form.get('event_date')
        event_type = request.form.get('event_type', 'general')
        
        try:
            models.create_event(title, description, event_date, event_type)
            flash('Event added successfully', 'success')
        except Exception as e:
            flash(f'Error adding event: {str(e)}', 'error')
        
        return redirect(url_for('main.events'))
    
    all_events = models.get_all_events()
    return render_template('events.html', events=all_events, admin=get_current_admin())

@bp.route('/events/<int:event_id>/delete', methods=['POST'])
@login_required
def delete_event(event_id):
    """Delete an event"""
    try:
        models.delete_event(event_id)
        flash('Event deleted successfully', 'success')
    except Exception as e:
        flash(f'Error deleting event: {str(e)}', 'error')
    
    return redirect(url_for('main.events'))

# Student Leave Routes
@bp.route('/students/leave', methods=['GET', 'POST'])
@login_required
def student_leave():
    """Student leave management"""
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        reason = request.form.get('reason')
        
        try:
            models.create_student_leave(student_id, start_date, end_date, reason)
            flash('Student leave recorded successfully', 'success')
        except Exception as e:
            flash(f'Error recording leave: {str(e)}', 'error')
        
        return redirect(url_for('main.student_leave'))
    
    students = models.get_all_students()
    all_leaves = models.get_all_student_leaves()
    return render_template('student_leave.html', students=students, leaves=all_leaves, admin=get_current_admin())

@bp.route('/students/on-leave')
@login_required
def students_on_leave():
    """View students currently on leave"""
    students = models.get_students_on_leave()
    return render_template('students_on_leave.html', students=students, admin=get_current_admin())

# Teacher Attendance Routes
@bp.route('/attendance/teachers', methods=['GET', 'POST'])
@login_required
def mark_teacher_attendance():
    """Mark attendance for teachers"""
    if request.method == 'POST':
        date = request.form.get('date')
        attendance_data = request.form.to_dict()
        
        # Process attendance
        for key, value in attendance_data.items():
            if key.startswith('status_'):
                teacher_id = key.split('_')[1]
                status = value
                remarks = attendance_data.get(f'remarks_{teacher_id}', '')
                
                try:
                    models.mark_teacher_attendance(teacher_id, date, status, remarks)
                except Exception as e:
                    flash(f'Error marking attendance: {str(e)}', 'error')
                    break
        else:
            flash('Teacher attendance marked successfully', 'success')
            return redirect(url_for('main.mark_teacher_attendance'))
    
    selected_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    teachers = models.get_all_teachers_attendance(selected_date)
    
    return render_template('mark_teacher_attendance.html', 
                         selected_date=selected_date,
                         teachers=teachers,
                         admin=get_current_admin())

@bp.route('/attendance/teachers/export', methods=['GET', 'POST'])
@login_required
def export_teacher_attendance():
    """Export teacher attendance report"""
    if request.method == 'POST':
        month = int(request.form.get('month'))
        year = int(request.form.get('year'))
        
        try:
            from backend.utils import generate_teacher_attendance_excel
            output_path = generate_teacher_attendance_excel(year, month)
            
            filename = os.path.basename(output_path)
            flash(f'Teacher attendance report generated successfully: {filename}', 'success')
            return send_file(output_path, as_attachment=True, download_name=filename)
        except Exception as e:
            flash(f'Error generating report: {str(e)}', 'error')
            return redirect(url_for('main.export_teacher_attendance'))
    
    now = datetime.now()
    return render_template('export_teacher_attendance.html', 
                         current_month=now.month, 
                         current_year=now.year,
                         admin=get_current_admin())
