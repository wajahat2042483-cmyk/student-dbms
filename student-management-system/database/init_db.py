import sqlite3
import bcrypt
import os
from datetime import datetime, timedelta

def get_db_path():
    """Get the database file path"""
    db_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database')
    return os.path.join(db_dir, 'school.db')

def init_database():
    """Initialize the database with schema and default data"""
    db_path = get_db_path()
    
    # Read schema
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r') as f:
        schema = f.read()
    
    # Create database and tables
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Execute schema
    cursor.executescript(schema)
    
    # Create default admin user
    password = 'admin123'
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    try:
        cursor.execute('''
            INSERT INTO admins (username, password_hash, full_name, email)
            VALUES (?, ?, ?, ?)
        ''', ('admin', password_hash, 'System Administrator', 'admin@school.com'))
        print("✓ Default admin user created (username: admin, password: admin123)")
    except sqlite3.IntegrityError:
        print("✓ Admin user already exists")
    
    # Initialize school settings
    try:
        cursor.execute('''
            INSERT INTO school_settings (school_name, academic_year)
            VALUES (?, ?)
        ''', ('The NorthStar Academy', '2024-25'))
        print("✓ School settings initialized")
    except sqlite3.IntegrityError:
        print("✓ School settings already exist")
    
    # Create sample fee structures (class, monthly_fee, admission_fee, annual_fee, exam_fee)
    fee_structures = [
        ('Nursery', 1500, 3000, 0, 500),
        ('KG1', 1800, 3500, 0, 800),
        ('KG2', 1800, 3500, 0, 800),
        ('Grade 1', 2000, 5000, 0, 1000),
        ('Grade 2', 2000, 5000, 0, 1000),
        ('Grade 3', 2200, 5000, 0, 1000),
        ('Grade 4', 2200, 5000, 0, 1000),
        ('Grade 5', 2500, 5000, 0, 1200),
        ('Grade 6', 2500, 5000, 0, 1200),
        ('Grade 7', 3000, 5000, 0, 1500),
        ('Grade 8', 3000, 5000, 0, 1500),
        ('Grade 9', 3500, 5000, 0, 1500),
        ('Grade 10', 3500, 5000, 0, 1500),
    ]
    
    for fee in fee_structures:
        try:
            cursor.execute('''
                INSERT INTO fee_structure (class, monthly_fee, admission_fee, annual_fee, exam_fee)
                VALUES (?, ?, ?, ?, ?)
            ''', fee)
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Fee structures created")
    
    conn.commit()
    conn.close()
    print(f"\n✓ Database initialized successfully at: {db_path}")
    return db_path

def create_sample_data():
    """Create sample students and teachers for testing"""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Sample students
    sample_students = [
        ('STU001', 'Ahmed', 'Ali', 'Muhammad Ali', '2010-05-15', 'Male', '123 Main Street, City', '0300-1234567', 'ahmed.ali@email.com', 'Grade 8', 'A', '1', '2020-08-01'),
        ('STU002', 'Fatima', 'Khan', 'Hassan Khan', '2011-03-20', 'Female', '456 Park Avenue, City', '0301-2345678', 'fatima.khan@email.com', 'Grade 7', 'A', '2', '2020-08-01'),
        ('STU003', 'Ali', 'Raza', 'Raza Ahmed', '2012-07-10', 'Male', '789 Garden Road, City', '0302-3456789', 'ali.raza@email.com', 'Grade 6', 'B', '3', '2021-08-01'),
    ]
    
    for student in sample_students:
        try:
            cursor.execute('''
                INSERT INTO students (student_id, first_name, last_name, father_name, date_of_birth, 
                                     gender, address, phone, email, class, section, roll_number, admission_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', student)
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Sample students created")
    
    # Sample teachers
    sample_teachers = [
        ('TCH001', 'Muhammad', 'Hassan', '1985-06-15', 'Male', '321 Teachers Colony, City', '0311-1111111', 'hassan@school.com', 'Masters in Mathematics', 'Mathematics', '2015-08-01', 50000),
        ('TCH002', 'Ayesha', 'Malik', '1988-09-20', 'Female', '654 Faculty Avenue, City', '0312-2222222', 'ayesha@school.com', 'Masters in English', 'English', '2016-08-01', 48000),
        ('TCH003', 'Imran', 'Ahmed', '1990-02-10', 'Male', '987 Staff Road, City', '0313-3333333', 'imran@school.com', 'Masters in Science', 'Science', '2017-08-01', 52000),
    ]
    
    for teacher in sample_teachers:
        try:
            cursor.execute('''
                INSERT INTO teachers (teacher_id, first_name, last_name, date_of_birth, gender, 
                                     address, phone, email, qualification, subject, join_date, salary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', teacher)
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Sample teachers created")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    print("Initializing database...")
    init_database()
    print("\nCreating sample data...")
    create_sample_data()
    print("\n✓ Setup complete!")
