# Setup Guide - The North Star Academy

## Quick Start

### 1. Install New Dependencies
Before running the application, install the new required packages:

```bash
pip install -r requirements.txt
```

This will install:
- `openpyxl` - For Excel attendance export
- `APScheduler` - For automatic monthly challan generation

### 2. Run the Application
```bash
python app.py
```

On first run, you'll see:
```
==================================================
  The North Star Academy
==================================================

Server starting...
Access the application at: http://localhost:5000

Default Admin Credentials:
  Username: admin
  Password: admin123

⚠️  IMPORTANT: Change the default password after first login!

📅 Automatic Features:
  - Monthly fee challans will be auto-generated on 1st of each month
==================================================
```

### 3. Initial Setup

#### Step 1: Login
1. Open browser to `http://localhost:5000`
2. Login with default credentials:
   - Username: `admin`
   - Password: `admin123`

#### Step 2: Update Admin Profile
1. Click on "System Administrator" in the top-right corner
2. Update your name (e.g., "Principal Name" or "Administrator Name")
3. Upload your photo (JPG/PNG, max 2MB)
4. Click "Update Profile"
5. Your photo will now appear in the navigation bar

#### Step 3: Change Password (IMPORTANT!)
1. From the profile page, click "Change Password"
2. Enter old password: `admin123`
3. Enter and confirm new password
4. Save changes

## New Features Overview

### 1. Admin Profile Management
**Access**: Click your name in the top-right corner

**Features**:
- Customize administrator name
- Upload profile photo
- Photo appears in navbar

### 2. Automatic Monthly Challans
**How it works**:
- Runs automatically on the 1st of each month at 00:01 AM
- Generates challans for ALL active students
- Uses fee structure based on each student's class
- No duplicate challans created
- Logs all activities

**Manual Trigger**:
1. Go to "Fees" → "Fee Management"
2. Click "Generate Monthly Challans (All Students)"
3. Confirm the action
4. View results in pending fees list

### 3. Excel Attendance Export
**How to use**:
1. Go to "Attendance" → "Attendance Report"
2. Select:
   - Student
   - Start Date
   - End Date
3. Click "Generate Report"
4. Click "Export to Excel" button
5. Open downloaded Excel file

**Excel Report Features**:
- School branding header
- Student information
- Color-coded status:
  - 🟢 Present (Green)
  - 🔴 Absent (Red)
  - 🟡 Leave (Yellow)
- Automatic summary with attendance percentage

## File Locations

### Generated Files
- **Admin Photos**: `static/uploads/admin_*.jpg` or `.png`
- **Excel Reports**: `static/exports/attendance_*.xlsx`
- **PDF Challans**: `static/challans/*.pdf`
- **Database**: `database/school.db`

### Log Files
- Check console output for scheduler logs
- All challan generation activities are logged

## Testing the New Features

### Test 1: Admin Profile
1. Login and go to profile
2. Upload a test image
3. Verify photo appears in navbar
4. Try updating name and see if it reflects everywhere

### Test 2: Monthly Challan Generation (Manual)
1. Ensure you have active students in system
2. Go to Fee Management
3. Click "Generate Monthly Challans (All Students)"
4. Check that new challans appear in pending fees
5. Try clicking again - should prevent duplicates

### Test 3: Excel Export
1. Mark some attendance for a student
2. Go to Attendance Report
3. Select the student and date range
4. Generate report and export to Excel
5. Open Excel file and verify formatting

## Troubleshooting

### Issue: Dependencies won't install
**Solution**: 
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Issue: Scheduler not starting
**Solution**: Check console for error messages. Scheduler starts automatically when app runs.

### Issue: Photo upload fails
**Solution**: 
- Check file size (must be < 2MB)
- Use JPG or PNG format only
- Ensure `static/uploads/` directory is writable

### Issue: Excel export fails
**Solution**:
- Ensure `openpyxl` is installed
- Check that `static/exports/` directory exists and is writable
- Verify student has attendance records for selected date range

### Issue: Automatic challan generation not working
**Solution**:
- Check that scheduler started (look for console message on startup)
- Verify date/time settings on server
- Run manual trigger to test if generation logic works

## Database Migration (For Existing Installations)

If you already have an existing database, you may need to add the new column:

```sql
-- Connect to database
sqlite3 database/school.db

-- Add photo_path column to admins table
ALTER TABLE admins ADD COLUMN photo_path TEXT;

-- Exit
.exit
```

## Support

For issues or questions:
1. Check CHANGELOG.md for detailed change information
2. Review console logs for error messages
3. Verify all dependencies are installed correctly

## Next Steps

After setup:
1. ✅ Update admin profile with your information
2. ✅ Change default password
3. ✅ Add/update student records
4. ✅ Set up fee structures for all classes
5. ✅ Test monthly challan generation
6. ✅ Mark attendance and test Excel export
7. ✅ Download and review PDF challans

The system is now fully configured with all new features!
