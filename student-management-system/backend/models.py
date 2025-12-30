import sqlite3
from datetime import datetime
import os

def get_db_connection():
    """Create a database connection"""
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'school.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# Student Model Functions
def get_all_students(status='active'):
    """Get all students with optional status filter"""
    conn = get_db_connection()
    if status:
        students = conn.execute('SELECT * FROM students WHERE status = ? ORDER BY class, roll_number', 
                               (status,)).fetchall()
    else:
        students = conn.execute('SELECT * FROM students ORDER BY class, roll_number').fetchall()
    conn.close()
    return students

def get_student_by_id(student_id):
    """Get a single student by ID"""
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    conn.close()
    return student

def get_student_by_student_id(student_id):
    """Get a single student by student ID (STU001, etc.)"""
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE student_id = ?', (student_id,)).fetchone()
    conn.close()
    return student

def create_student(data):
    """Create a new student"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO students (student_id, first_name, last_name, father_name, date_of_birth,
                            gender, address, phone, email, class, section, roll_number, 
                            admission_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data['student_id'], data['first_name'], data['last_name'], data['father_name'],
          data['date_of_birth'], data['gender'], data['address'], data['phone'],
          data['email'], data['class'], data['section'], data['roll_number'],
          data['admission_date'], data.get('status', 'active')))
    
    conn.commit()
    student_id = cursor.lastrowid
    conn.close()
    return student_id

def update_student(student_id, data):
    """Update an existing student"""
    conn = get_db_connection()
    data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn.execute('''
        UPDATE students 
        SET first_name = ?, last_name = ?, father_name = ?, date_of_birth = ?,
            gender = ?, address = ?, phone = ?, email = ?, class = ?, 
            section = ?, roll_number = ?, status = ?, updated_at = ?
        WHERE id = ?
    ''', (data['first_name'], data['last_name'], data['father_name'], data['date_of_birth'],
          data['gender'], data['address'], data['phone'], data['email'], data['class'],
          data['section'], data['roll_number'], data['status'], data['updated_at'], student_id))
    
    conn.commit()
    conn.close()

def delete_student(student_id):
    """Delete a student (soft delete by changing status)"""
    conn = get_db_connection()
    conn.execute('UPDATE students SET status = ? WHERE id = ?', ('inactive', student_id))
    conn.commit()
    conn.close()

def search_students(query):
    """Search students by name, student_id, or class"""
    conn = get_db_connection()
    search_query = f'%{query}%'
    students = conn.execute('''
        SELECT * FROM students 
        WHERE (first_name LIKE ? OR last_name LIKE ? OR student_id LIKE ? OR class LIKE ?)
        AND status = 'active'
        ORDER BY class, roll_number
    ''', (search_query, search_query, search_query, search_query)).fetchall()
    conn.close()
    return students

# Teacher Model Functions
def get_all_teachers(status='active'):
    """Get all teachers with optional status filter"""
    conn = get_db_connection()
    if status:
        teachers = conn.execute('SELECT * FROM teachers WHERE status = ? ORDER BY first_name', 
                               (status,)).fetchall()
    else:
        teachers = conn.execute('SELECT * FROM teachers ORDER BY first_name').fetchall()
    conn.close()
    return teachers

def get_teacher_by_id(teacher_id):
    """Get a single teacher by ID"""
    conn = get_db_connection()
    teacher = conn.execute('SELECT * FROM teachers WHERE id = ?', (teacher_id,)).fetchone()
    conn.close()
    return teacher

def create_teacher(data):
    """Create a new teacher"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO teachers (teacher_id, first_name, last_name, date_of_birth, gender,
                            address, phone, email, qualification, subject, join_date, 
                            salary, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data['teacher_id'], data['first_name'], data['last_name'], data['date_of_birth'],
          data['gender'], data['address'], data['phone'], data['email'],
          data['qualification'], data['subject'], data['join_date'], data['salary'],
          data.get('status', 'active')))
    
    conn.commit()
    teacher_id = cursor.lastrowid
    conn.close()
    return teacher_id

def update_teacher(teacher_id, data):
    """Update an existing teacher"""
    conn = get_db_connection()
    data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn.execute('''
        UPDATE teachers 
        SET first_name = ?, last_name = ?, date_of_birth = ?, gender = ?,
            address = ?, phone = ?, email = ?, qualification = ?, subject = ?,
            salary = ?, status = ?, updated_at = ?
        WHERE id = ?
    ''', (data['first_name'], data['last_name'], data['date_of_birth'], data['gender'],
          data['address'], data['phone'], data['email'], data['qualification'],
          data['subject'], data['salary'], data['status'], data['updated_at'], teacher_id))
    
    conn.commit()
    conn.close()

def delete_teacher(teacher_id):
    """Delete a teacher (soft delete by changing status)"""
    conn = get_db_connection()
    conn.execute('UPDATE teachers SET status = ? WHERE id = ?', ('inactive', teacher_id))
    conn.commit()
    conn.close()

# Fee Model Functions
def get_fee_structure():
    """Get all fee structures"""
    conn = get_db_connection()
    fees = conn.execute('SELECT * FROM fee_structure ORDER BY class').fetchall()
    conn.close()
    return fees

def get_fee_structure_by_class(class_name):
    """Get fee structure for a specific class"""
    conn = get_db_connection()
    fee = conn.execute('SELECT * FROM fee_structure WHERE class = ?', (class_name,)).fetchone()
    conn.close()
    return fee

def update_fee_structure(class_name, monthly_fee, admission_fee, annual_fee, exam_fee):
    """Update fee structure for a specific class"""
    conn = get_db_connection()
    updated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Check if fee structure exists
    existing = conn.execute('SELECT id FROM fee_structure WHERE class = ?', (class_name,)).fetchone()
    
    if existing:
        # Update existing
        conn.execute('''
            UPDATE fee_structure 
            SET monthly_fee = ?, admission_fee = ?, annual_fee = ?, exam_fee = ?, updated_at = ?
            WHERE class = ?
        ''', (monthly_fee, admission_fee, annual_fee, exam_fee, updated_at, class_name))
    else:
        # Insert new
        conn.execute('''
            INSERT INTO fee_structure (class, monthly_fee, admission_fee, annual_fee, exam_fee)
            VALUES (?, ?, ?, ?, ?)
        ''', (class_name, monthly_fee, admission_fee, annual_fee, exam_fee))
    
    conn.commit()
    conn.close()

def create_fee_record(data):
    """Create a new fee record/challan"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO fee_records (challan_number, student_id, month, year, amount,
                                due_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (data['challan_number'], data['student_id'], data['month'], data['year'],
          data['amount'], data['due_date'], 'pending'))
    
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id

def get_student_fee_records(student_id):
    """Get all fee records for a student"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT * FROM fee_records 
        WHERE student_id = ? 
        ORDER BY year DESC, month DESC
    ''', (student_id,)).fetchall()
    conn.close()
    return records

def update_fee_payment(record_id, payment_date, payment_method):
    """Update fee record with payment information"""
    conn = get_db_connection()
    conn.execute('''
        UPDATE fee_records 
        SET status = 'paid', payment_date = ?, payment_method = ?
        WHERE id = ?
    ''', (payment_date, payment_method, record_id))
    conn.commit()
    conn.close()

def get_pending_fees():
    """Get all pending fee records"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT fr.*, s.student_id, s.first_name, s.last_name, s.class
        FROM fee_records fr
        JOIN students s ON fr.student_id = s.id
        WHERE fr.status = 'pending'
        ORDER BY fr.due_date
    ''').fetchall()
    conn.close()
    return records

def get_paid_fees_by_class():
    """Get all paid fee records grouped by class"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT fr.*, s.student_id, s.first_name, s.last_name, s.class, s.section
        FROM fee_records fr
        JOIN students s ON fr.student_id = s.id
        WHERE fr.status = 'paid'
        ORDER BY s.class, s.section, s.roll_number
    ''').fetchall()
    conn.close()
    return records

# Attendance Model Functions
def mark_student_attendance(student_id, date, status, remarks=''):
    """Mark attendance for a student"""
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO student_attendance (student_id, date, status, remarks)
            VALUES (?, ?, ?, ?)
        ''', (student_id, date, status, remarks))
        conn.commit()
    except sqlite3.IntegrityError:
        # Update if already exists
        conn.execute('''
            UPDATE student_attendance 
            SET status = ?, remarks = ?
            WHERE student_id = ? AND date = ?
        ''', (status, remarks, student_id, date))
        conn.commit()
    conn.close()

def get_student_attendance(student_id, start_date=None, end_date=None):
    """Get attendance records for a student"""
    conn = get_db_connection()
    if start_date and end_date:
        records = conn.execute('''
            SELECT * FROM student_attendance 
            WHERE student_id = ? AND date BETWEEN ? AND ?
            ORDER BY date DESC
        ''', (student_id, start_date, end_date)).fetchall()
    else:
        records = conn.execute('''
            SELECT * FROM student_attendance 
            WHERE student_id = ?
            ORDER BY date DESC
        ''', (student_id,)).fetchall()
    conn.close()
    return records

def mark_teacher_attendance(teacher_id, date, status, remarks=''):
    """Mark attendance for a teacher"""
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO teacher_attendance (teacher_id, date, status, remarks)
            VALUES (?, ?, ?, ?)
        ''', (teacher_id, date, status, remarks))
        conn.commit()
    except sqlite3.IntegrityError:
        # Update if already exists
        conn.execute('''
            UPDATE teacher_attendance 
            SET status = ?, remarks = ?
            WHERE teacher_id = ? AND date = ?
        ''', (status, remarks, teacher_id, date))
        conn.commit()
    conn.close()

def get_class_attendance(class_name, date):
    """Get attendance for all students in a class on a specific date"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT s.id, s.student_id, s.first_name, s.last_name, s.roll_number,
               COALESCE(sa.status, 'unmarked') as status, sa.remarks
        FROM students s
        LEFT JOIN student_attendance sa ON s.id = sa.student_id AND sa.date = ?
        WHERE s.class = ? AND s.status = 'active'
        ORDER BY s.roll_number
    ''', (date, class_name)).fetchall()
    conn.close()
    return records

def get_attendance_summary(student_id, start_date, end_date):
    """Get attendance summary with statistics"""
    conn = get_db_connection()
    summary = conn.execute('''
        SELECT 
            COUNT(*) as total_days,
            SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present,
            SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) as absent,
            SUM(CASE WHEN status = 'leave' THEN 1 ELSE 0 END) as leave
        FROM student_attendance
        WHERE student_id = ? AND date BETWEEN ? AND ?
    ''', (student_id, start_date, end_date)).fetchone()
    conn.close()
    return summary

# School Settings Functions
def get_school_settings():
    """Get school settings"""
    conn = get_db_connection()
    settings = conn.execute('SELECT * FROM school_settings ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()
    return settings

def update_school_settings(school_name, academic_year, school_logo=None):
    """Update school settings"""
    conn = get_db_connection()
    settings = get_school_settings()
    
    if settings:
        if school_logo:
            conn.execute('''
                UPDATE school_settings 
                SET school_name = ?, academic_year = ?, school_logo = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (school_name, academic_year, school_logo, settings['id']))
        else:
            conn.execute('''
                UPDATE school_settings 
                SET school_name = ?, academic_year = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (school_name, academic_year, settings['id']))
    else:
        conn.execute('''
            INSERT INTO school_settings (school_name, academic_year, school_logo)
            VALUES (?, ?, ?)
        ''', (school_name, academic_year, school_logo))
    
    conn.commit()
    conn.close()

# Timetable Functions
def get_timetable_by_class(class_name):
    """Get timetable for a specific class"""
    conn = get_db_connection()
    timetable = conn.execute('''
        SELECT t.*, te.first_name, te.last_name 
        FROM timetable t
        LEFT JOIN teachers te ON t.teacher_id = te.id
        WHERE t.class = ?
        ORDER BY t.day_of_week, t.period_number
    ''', (class_name,)).fetchall()
    conn.close()
    return timetable

def create_timetable_entry(data):
    """Create a new timetable entry"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO timetable (class, day_of_week, period_number, subject, teacher_id, start_time, end_time, room_number)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data['class'], data['day_of_week'], data['period_number'], data['subject'], 
              data.get('teacher_id'), data['start_time'], data['end_time'], data.get('room_number')))
        conn.commit()
        entry_id = cursor.lastrowid
        conn.close()
        return entry_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def update_timetable_entry(entry_id, data):
    """Update a timetable entry"""
    conn = get_db_connection()
    conn.execute('''
        UPDATE timetable
        SET subject = ?, teacher_id = ?, start_time = ?, end_time = ?, room_number = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (data['subject'], data.get('teacher_id'), data['start_time'], data['end_time'], data.get('room_number'), entry_id))
    conn.commit()
    conn.close()

def delete_timetable_entry(entry_id):
    """Delete a timetable entry"""
    conn = get_db_connection()
    conn.execute('DELETE FROM timetable WHERE id = ?', (entry_id,))
    conn.commit()
    conn.close()

def get_teachers_by_subject(subject):
    """Get teachers who teach a specific subject"""
    conn = get_db_connection()
    teachers = conn.execute('''
        SELECT * FROM teachers 
        WHERE subject = ? AND status = 'active'
    ''', (subject,)).fetchall()
    conn.close()
    return teachers

# Events Functions
def get_all_events():
    """Get all events"""
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM events ORDER BY event_date ASC').fetchall()
    conn.close()
    return events

def get_upcoming_events(limit=5):
    """Get upcoming events"""
    conn = get_db_connection()
    events = conn.execute('''
        SELECT * FROM events 
        WHERE event_date >= date('now')
        ORDER BY event_date ASC
        LIMIT ?
    ''', (limit,)).fetchall()
    conn.close()
    return events

def create_event(title, description, event_date, event_type='general'):
    """Create a new event"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO events (title, description, event_date, event_type)
        VALUES (?, ?, ?, ?)
    ''', (title, description, event_date, event_type))
    conn.commit()
    event_id = cursor.lastrowid
    conn.close()
    return event_id

def delete_event(event_id):
    """Delete an event"""
    conn = get_db_connection()
    conn.execute('DELETE FROM events WHERE id = ?', (event_id,))
    conn.commit()
    conn.close()

# Student Leave Functions
def create_student_leave(student_id, start_date, end_date, reason):
    """Create a student leave record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO student_leave (student_id, start_date, end_date, reason)
        VALUES (?, ?, ?, ?)
    ''', (student_id, start_date, end_date, reason))
    conn.commit()
    leave_id = cursor.lastrowid
    conn.close()
    return leave_id

def get_students_on_leave():
    """Get all students currently on leave"""
    conn = get_db_connection()
    students = conn.execute('''
        SELECT sl.*, s.student_id, s.first_name, s.last_name, s.class, s.section
        FROM student_leave sl
        JOIN students s ON sl.student_id = s.id
        WHERE sl.status = 'active'
        AND date('now') BETWEEN sl.start_date AND sl.end_date
        ORDER BY sl.start_date DESC
    ''').fetchall()
    conn.close()
    return students

def get_student_leave_history(student_id):
    """Get leave history for a specific student"""
    conn = get_db_connection()
    leaves = conn.execute('''
        SELECT * FROM student_leave
        WHERE student_id = ?
        ORDER BY start_date DESC
    ''', (student_id,)).fetchall()
    conn.close()
    return leaves

def get_all_student_leaves():
    """Get all student leave records"""
    conn = get_db_connection()
    leaves = conn.execute('''
        SELECT sl.*, s.student_id, s.first_name, s.last_name, s.class, s.section
        FROM student_leave sl
        JOIN students s ON sl.student_id = s.id
        WHERE sl.status = 'active'
        ORDER BY sl.start_date DESC
    ''').fetchall()
    conn.close()
    return leaves

# Teacher Attendance Functions (additional to existing)
def get_teacher_attendance(teacher_id, start_date, end_date):
    """Get attendance records for a specific teacher"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT * FROM teacher_attendance
        WHERE teacher_id = ? AND date BETWEEN ? AND ?
        ORDER BY date DESC
    ''', (teacher_id, start_date, end_date)).fetchall()
    conn.close()
    return records

def get_all_teachers_attendance(date):
    """Get attendance for all teachers on a specific date"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT t.id, t.teacher_id, t.first_name, t.last_name, t.subject,
               COALESCE(ta.status, 'unmarked') as status, ta.remarks
        FROM teachers t
        LEFT JOIN teacher_attendance ta ON t.id = ta.teacher_id AND ta.date = ?
        WHERE t.status = 'active'
        ORDER BY t.first_name
    ''', (date,)).fetchall()
    conn.close()
    return records
