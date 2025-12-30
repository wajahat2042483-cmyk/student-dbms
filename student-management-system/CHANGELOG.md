# Changelog - The North Star Academy Updates

## Recent Updates - October 2025

### 🏫 Rebranding
- **Changed all references** from "SMS" and "Student Management System" to "The North Star Academy"
- Updated throughout:
  - Application interface (navbar, login page, dashboard)
  - PDF challan generation
  - All HTML templates
  - Console startup messages

### 👤 Administrator Profile Management
- Added administrator profile customization feature
- **New Features**:
  - Update administrator full name
  - Upload and manage profile photo (JPG/PNG, max 2MB)
  - Profile photo displayed in navigation bar
  - Easy access via clicking admin name in navbar
- **Database Changes**:
  - Added `photo_path` field to `admins` table
- **New Files**:
  - `templates/admin_profile.html` - Profile management page
  - Updated `backend/auth.py` with `update_admin_profile()` function
- **New Routes**:
  - `/admin/profile` - View and update profile

### 📊 Excel Export for Attendance
- Added ability to export attendance reports to Excel format
- **Features**:
  - Comprehensive Excel reports with school branding
  - Color-coded attendance status:
    - Present: Green
    - Absent: Red
    - Leave: Yellow
  - Includes student information and date range
  - Automatic summary calculations (total days, present, absent, leave, percentage)
  - Professional formatting with borders and styling
- **New Dependencies**:
  - `openpyxl==3.1.2` - Excel file generation
- **New Functions**:
  - `export_attendance_to_excel()` in `backend/utils.py`
- **New Routes**:
  - `/attendance/export-excel` - Download attendance as Excel

### 🗓️ Automatic Monthly Challan Generation
- Implemented automated system to generate fee challans monthly
- **Features**:
  - Automatic generation on 1st of every month at 00:01 AM
  - Generates challans for all active students
  - Uses fee structure based on each student's class
  - Prevents duplicate challan generation
  - Comprehensive logging for monitoring
  - Manual trigger option available in Fee Management page
- **New Dependencies**:
  - `APScheduler==3.10.4` - Background task scheduling
- **New Files**:
  - `backend/scheduler.py` - Scheduler implementation with:
    - `generate_monthly_challans()` - Main generation function
    - `start_scheduler()` - Initialize background scheduler
    - `stop_scheduler()` - Graceful shutdown
- **Updated Files**:
  - `app.py` - Integrated scheduler on startup
  - `templates/fees.html` - Added manual trigger button
- **New Routes**:
  - `/fees/generate-monthly` - Manual trigger for bulk generation

## Technical Changes

### File Structure
```
New Files:
├── templates/admin_profile.html
├── backend/scheduler.py
└── CHANGELOG.md

Modified Files:
├── app.py
├── backend/auth.py
├── backend/routes.py
├── backend/utils.py
├── backend/__init__.py
├── database/schema.sql
├── requirements.txt
├── README.md
└── templates/
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── students.html
    ├── add_student.html
    ├── attendance_report.html
    └── fees.html
```

### New Dependencies Added
```txt
openpyxl==3.1.2          # Excel file generation
APScheduler==3.10.4      # Automated scheduling
```

### Database Schema Changes
- Added `photo_path TEXT` field to `admins` table

### New Directories
- `static/uploads/` - Stores admin profile photos
- `static/exports/` - Stores generated Excel attendance reports
- `static/challans/` - Stores generated PDF challans (existing, documented)

## Installation Notes

After pulling these updates:

1. **Update dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Migration** (if existing database):
   The application will automatically handle the schema update for the new `photo_path` field.
   If you encounter issues, you may need to manually add the column:
   ```sql
   ALTER TABLE admins ADD COLUMN photo_path TEXT;
   ```

3. **First Run**:
   - The scheduler will start automatically
   - Console will display confirmation of scheduler activation
   - Monthly challan generation is scheduled for 1st of each month at 00:01 AM

## Usage Guide

### Admin Profile Management
1. Click on your name in the top-right navigation bar
2. Update your name and/or upload a profile photo
3. Supported formats: JPG, PNG (max 2MB)
4. Photo will appear in the navigation bar

### Excel Attendance Export
1. Go to Attendance → Attendance Report
2. Select student, date range, and generate report
3. Click "Export to Excel" button
4. Download and open the Excel file with full formatting

### Monthly Challan Generation
**Automatic**: System generates challans automatically on the 1st of each month

**Manual Trigger**:
1. Go to Fee Management
2. Click "Generate Monthly Challans (All Students)"
3. Confirm the action
4. System will generate challans for all active students for current month

## Notes
- All challans now display "THE NORTH STAR ACADEMY" branding
- Automatic challan generation includes duplicate checking
- Excel exports are stored temporarily and can be deleted after download
- Admin photos are stored permanently in `static/uploads/`
