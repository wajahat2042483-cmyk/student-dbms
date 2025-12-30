# Student Management System - Reports & Updates

## 🎉 Latest Features Added

### 1. Delete Functionality
- **Students**: Delete button added with confirmation dialog
- **Teachers**: Delete button added with confirmation dialog
- Both use soft-delete (mark as inactive) to preserve data integrity

### 2. One-Click Application Launch
- **File**: `start.bat`
- **Usage**: Double-click `start.bat` to automatically:
  - Start the Flask server
  - Wait for initialization
  - Open http://localhost:5000 in your default browser

### 3. Automated Monthly Reports System

#### 📁 Reports Folder Structure
```
reports/
├── attendance/          # Monthly attendance reports
├── fees_received/       # Monthly fees received reports
└── fees_pending/        # Monthly fees pending reports
```

#### 📊 Report Types

##### A. **Attendance Reports**
- **Location**: `reports/attendance/`
- **Format**: `Attendance_MonthName_Year.xlsx`
- **Features**:
  - Separate sheets for each class
  - Shows Present, Absent, Leave counts
  - Attendance percentage for each student
  - Class-wise summary
  - **Editable**: All cells can be modified in Excel

##### B. **Fees Received Reports**
- **Location**: `reports/fees_received/`
- **Format**: `Fees_Received_MonthName_Year.xlsx`
- **Features**:
  - Student details with payment information
  - Payment date and method
  - Total amount received
  - Sorted by class and section
  - **Editable**: All cells can be modified in Excel

##### C. **Fees Pending Reports**
- **Location**: `reports/fees_pending/`
- **Format**: `Fees_Pending_MonthName_Year.xlsx`
- **Features**:
  - Student details with due dates
  - Contact information (phone numbers)
  - Overdue fees highlighted in red
  - Total pending amount
  - **Editable**: All cells can be modified in Excel

### 4. Improved Attendance Section

#### Class-Wise Attendance
- **New Workflow**:
  1. Open Attendance Management
  2. Select Date and Class
  3. Load students from that class
  4. Mark attendance for entire class at once
  5. Generate and export reports

#### Export Options
- **Monthly Attendance**: Export class-wise attendance for any month
- **Student Reports**: Individual student attendance with summary
- **Format**: Professional Excel files with proper formatting

### 5. Automated Monthly Generation

#### Scheduler Tasks
The system automatically generates reports on the **1st of every month at 00:30 AM**:

1. **Attendance Report** for previous month
2. **Fees Received Report** for previous month
3. **Fees Pending Report** for previous month

#### Manual Export
You can also manually generate reports for any month:
- Go to **Attendance Management** → Click "Export Monthly Attendance"
- Go to **Fees Pending** → Click "Export Pending Fees (Excel)"
- Go to **Paid Fees** → Click "Export Received Fees (Excel)"

## 📋 How to Use

### Starting the Application
```bash
# Option 1: Double-click
start.bat

# Option 2: Manual
python app.py
```

### Marking Attendance (Class-Wise)
1. Navigate to **Attendance Management**
2. Select date and class from dropdown
3. Click "Load Students"
4. Mark attendance for each student
5. Click "Save Attendance"

### Exporting Reports
1. **Attendance**: Attendance → Export Monthly Attendance → Select Month/Year → Download
2. **Fees Received**: Paid Fees → Export Received Fees → Select Month/Year → Download
3. **Fees Pending**: Fee Management → Export Pending Fees → Select Month/Year → Download

### Deleting Records
1. Navigate to Students or Teachers list
2. Click "Delete" button next to the record
3. Confirm the deletion in the dialog
4. Record is marked inactive (soft delete)

## 🔄 Monthly Process Flow

```
Day 1, 00:01 AM → Generate fee challans for all students
Day 1, 00:30 AM → Generate Excel reports for previous month
                  ├── Attendance report (all classes)
                  ├── Fees received report
                  └── Fees pending report
```

## 📝 Excel File Features

All generated Excel files are:
- ✅ **Fully Editable**: Modify any cell as needed
- ✅ **Professionally Formatted**: Headers, borders, colors
- ✅ **Print-Ready**: Optimized column widths
- ✅ **Color Coded**: Status indicators (green/red/yellow)
- ✅ **Persistent**: Saved in reports folder for archive

## 🎨 Color Coding

### Attendance Reports
- 🟢 **Green**: Present
- 🔴 **Red**: Absent
- 🟡 **Yellow**: Leave

### Fees Reports
- 🔴 **Red Background**: Overdue fees (in pending reports)

## 🔧 Technical Details

### Technologies Used
- **Flask**: Web framework
- **SQLite**: Database
- **openpyxl**: Excel generation
- **APScheduler**: Automated tasks
- **ReportLab**: PDF generation

### Report Generation Functions
- `generate_monthly_attendance_excel(year, month)`
- `generate_monthly_fees_received_excel(year, month)`
- `generate_monthly_fees_pending_excel(year, month)`

## 📞 Support

For issues or questions:
1. Check the console for error messages
2. Verify reports folder exists
3. Ensure openpyxl is installed: `pip install openpyxl`
4. Check scheduler logs in console

## 🚀 Future Enhancements

- Email notifications for overdue fees
- SMS integration for attendance
- Advanced analytics dashboard
- Multi-language support
- Mobile app integration
