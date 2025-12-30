# The North Star Academy - School Management System

A comprehensive offline school management system with admin authentication, student/teacher management, fee generation, attendance tracking, and automated monthly challan generation.

## Features

- **Admin Authentication**: Secure login panel with session management
- **Admin Profile Management**: Customize administrator name and upload profile photo
- **Student Management**: Add, edit, delete, and view student records
- **Teacher Management**: Complete CRUD operations for teacher records
- **Fee Management**: 
  - Generate fee challans for individual students
  - Manual bulk challan generation for all students
  - **Automatic Monthly Challan Generation**: System automatically generates challans on the 1st of every month
  - Track payments and manage fee structures
  - Export challans as PDF
- **Attendance Management**: 
  - Mark and track attendance for students and teachers
  - **Export Attendance to Excel**: Generate detailed Excel reports with color-coded status
  - View attendance summaries and percentages
- **Offline Operation**: Fully functional without internet connection
- **Data Export**: Generate PDF reports for fee challans and Excel reports for attendance

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **PDF Generation**: ReportLab

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Access the application at `http://localhost:5000`

**Note**: The first time you run the application, the database will be automatically initialized with sample data and the automated scheduler will start.

## Default Admin Credentials

- **Username**: admin
- **Password**: admin123

**⚠️ IMPORTANT: Change the default password after first login!**

## Project Structure

```
student-management-system/
├── app.py                 # Main application entry point
├── backend/
│   ├── auth.py           # Authentication logic
│   ├── models.py         # Database models
│   ├── routes.py         # API routes
│   └── utils.py          # Utility functions
├── database/
│   ├── init_db.py        # Database initialization
│   └── schema.sql        # Database schema
├── static/
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript files
│   └── images/           # Image assets
├── templates/            # HTML templates
└── requirements.txt      # Python dependencies
```

## Usage

### Student Management
- Add new students with complete information
- Edit existing student records
- Delete students from the system
- View all students with search and filter options

### Teacher Management
- Manage teacher records
- Assign subjects and classes
- Track teacher information

### Fee Management
- Create fee structures by class
- Generate fee challans for individual students
- **Automatic Monthly Generation**: System automatically creates challans for all active students on the 1st of each month
- Manual bulk generation option available in Fee Management section
- Track payment status (pending/paid)
- Export challans as PDF with school branding (The North Star Academy)

### Attendance Management
- Mark daily attendance for students by class
- View attendance reports with detailed summaries
- Calculate attendance percentages automatically
- Filter by date range
- **Export to Excel**: Generate comprehensive Excel reports with:
  - Color-coded status (Present: Green, Absent: Red, Leave: Yellow)
  - Complete student information
  - Summary statistics
  - Attendance percentage calculation

### Admin Profile
- Update administrator name
- Upload and manage profile photo
- Photo displayed in navigation bar
- Easy access to profile settings

## Security Features

- Password hashing with bcrypt
- Session-based authentication
- CSRF protection
- SQL injection prevention with parameterized queries
- Input validation and sanitization

## Database Schema

The system uses SQLite with the following main tables:
- **admins**: Admin user credentials
- **students**: Student information
- **teachers**: Teacher information
- **fees**: Fee structure and payment records
- **attendance**: Attendance records for students and teachers

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the documentation in the code comments.
