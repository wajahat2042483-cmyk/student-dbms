import sqlite3
import os

# Get database path
db_path = os.path.join(os.path.dirname(__file__), 'database', 'school.db')

print(f"Checking database at: {db_path}")

if not os.path.exists(db_path):
    print("ERROR: Database not found!")
    print("Please run: python database/init_db.py")
    exit(1)

# Connect to database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check if school_settings table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='school_settings'")
result = cursor.fetchone()

if result:
    print("✓ school_settings table already exists")
else:
    print("Adding school_settings table...")
    
    # Create school_settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS school_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            school_name TEXT DEFAULT 'The North Star Academy',
            school_logo TEXT,
            academic_year TEXT DEFAULT '2024-25',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default settings
    cursor.execute('''
        INSERT INTO school_settings (school_name, academic_year)
        VALUES (?, ?)
    ''', ('The North Star Academy', '2024-25'))
    
    conn.commit()
    print("✓ school_settings table created and initialized")

# Check if timetable table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='timetable'")
result = cursor.fetchone()

if result:
    print("✓ timetable table already exists")
else:
    print("Adding timetable table...")
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class TEXT NOT NULL,
            day_of_week TEXT NOT NULL,
            period_number INTEGER NOT NULL,
            subject TEXT NOT NULL,
            teacher_id INTEGER,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            room_number TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES teachers (id) ON DELETE SET NULL,
            UNIQUE(class, day_of_week, period_number)
        )
    ''')
    
    # Create index
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_timetable_class ON timetable(class)')
    
    conn.commit()
    print("✓ timetable table created")

conn.close()
print("\n✓ Database update complete!")
