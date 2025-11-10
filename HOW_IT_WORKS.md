# 🎯 MyRemoteDesk - How It Works

## 📊 Overview

MyRemoteDesk is a **complete remote employee monitoring and management platform** that helps organizations track, manage, and optimize their remote workforce.

---

## 👥 Two Main User Types

### 1️⃣ **Organization (Admin/Manager)**
- Employers, managers, company owners
- Full control over the system
- Can monitor and manage employees

### 2️⃣ **Employee (Staff/Worker)**
- Remote workers being monitored
- Limited access (can see own data)
- Tracked by desktop application

---

## 🔄 Complete Application Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────┘

   👨‍💼 ORGANIZATION                    👨‍💻 EMPLOYEE
        │                                  │
        ├─── Web Browser ──┐               ├─── Desktop App
        │                  │               │    (Monitoring)
        ↓                  ↓               ↓
   ┌──────────┐      ┌──────────┐    ┌──────────┐
   │ Register │      │  Login   │    │ Desktop  │
   │   Org    │      │  Portal  │    │  Client  │
   └────┬─────┘      └────┬─────┘    └────┬─────┘
        │                 │                │
        └─────────┬───────┴────────────────┘
                  ↓
        ┌─────────────────────┐
        │   Django Web App    │
        │   (localhost:8000)  │
        └──────────┬──────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ↓                     ↓
   ┌─────────┐         ┌──────────┐
   │PostgreSQL│         │  Email   │
   │ Database │         │  Server  │
   └──────────┘         └──────────┘
```

---

## 🚀 Step-by-Step: How It Works

### **Phase 1: Organization Setup**

#### Step 1: Organization Registration
```
1. Organization visits: http://localhost:8000/SignUpOrg
2. Fills registration form:
   - Organization Name
   - Email (e.g., company@example.com)
   - Password
   - Contact Number
   - Website
   - Address
3. System sends OTP to email
4. Organization enters OTP to verify
5. Account created in database
```

**What Happens Behind the Scenes:**
```python
# In app/views.py - org_register function
- Generate random OTP
- Store temp data in session
- Send OTP email via Gmail SMTP
- Redirect to verification page
- On correct OTP: Create Organization record in database
```

---

#### Step 2: Organization Login
```
1. Visit: http://localhost:8000/LoginOrg
2. Enter email and password
3. System verifies credentials from database
4. Session created (logged in)
5. Redirected to Organization Dashboard
```

**Session Management:**
```python
request.session['o_email'] = org_email
request.session['o_name'] = org_name
# User stays logged in until logout
```

---

### **Phase 2: Employee Management**

#### Step 3: Adding Employees
```
Organization Dashboard → Create Employee

Organization fills form:
- Employee Name
- Employee Email
- Department
- Designation
- Contact

System automatically:
1. Generates random password
2. Creates employee account
3. Sends email with login credentials
4. Employee can now login
```

**Database:**
```
Employee Table:
- e_id (auto-increment)
- e_name
- e_email
- e_password (hashed)
- o_id (linked to organization)
- e_contact
- created_at
```

---

### **Phase 3: Desktop Monitoring Application**

#### Step 4: Employee Installs Desktop App
```
1. Employee downloads desktop app (Electron)
2. Installs on their computer
3. Logs in with credentials
```

#### Step 5: Monitoring Begins
```
Desktop App (Running in Background):
├── Tracks active window/application
├── Records time spent on each app
├── Takes periodic screenshots
├── Monitors power status (on/off)
├── Logs keyboard/mouse activity
└── Sends data to server every X minutes
```

**How Monitoring Works:**

```python
# Desktop App (Python Script: engine/moni.py)

While employee is working:
    1. Get current active window/app name
    2. Track time spent
    3. Capture screenshot (if enabled)
    4. Record as monitoring data
    5. Send to Django API via HTTP POST
    
Data sent:
{
    "employee_id": 123,
    "app_name": "Google Chrome",
    "website": "github.com",
    "time_spent": 300, // seconds
    "screenshot": "base64_image_data",
    "timestamp": "2024-11-07 10:30:00"
}
```

**Backend Processing:**
```python
# Django receives data and stores in database
WorkProductivityDataset.objects.create(
    e_id=employee_id,
    app_name=app_name,
    time_spent=time_spent,
    date=today
)

ScreenShotsMonitoring.objects.create(
    e_id=employee_id,
    screenshot=screenshot_data,
    timestamp=timestamp
)
```

---

### **Phase 4: Project Management**

#### Step 6: Creating Projects
```
Organization Dashboard → Create Project

Creates:
1. Project (e.g., "Website Redesign")
2. Boards (e.g., "To Do", "In Progress", "Done")
3. Tasks (e.g., "Design Homepage")

Workflow:
Project → Contains Boards → Contains Tasks
```

**Database Structure:**
```
Project Table:
- p_id
- p_name
- p_description
- o_id (organization)

Board Table:
- b_id
- b_name
- p_id (belongs to project)

Task Table:
- t_id
- t_name
- t_description
- b_id (belongs to board)
- assigned_to (employee)
- status (pending/complete)
```

---

#### Step 7: Assigning Work
```
1. Organization assigns employee to project
2. Organization creates tasks
3. Assigns tasks to specific employees
4. Employee receives email notification

Employee Portal:
- Views assigned projects
- Sees their tasks
- Marks tasks as complete
- Updates progress
```

---

### **Phase 5: Attendance & Time Tracking**

#### Step 8: Automatic Attendance
```
When Employee Logs into Desktop App:
┌────────────────────────────────────┐
│ Login Event Captured               │
├────────────────────────────────────┤
│ • Login Time: 9:00 AM              │
│ • IP Address: 192.168.1.100        │
│ • Location: New York, USA          │
│ • Device Info: Windows 11          │
└────────────────────────────────────┘
        ↓
Stored in AttendanceLogs table

When Employee Logs Out:
- Logout time recorded
- Total working hours calculated
```

**Attendance Report:**
```
Organization can view:
- Daily attendance
- Login/logout times
- Total hours worked
- Location tracking
- Date range filtering
```

---

### **Phase 6: Leave Management**

#### Step 9: Leave Requests
```
Employee Flow:
1. Employee applies for leave
   - Start date
   - End date
   - Reason
   - Leave type (sick, vacation, etc.)

2. Leave request stored in database
3. Email sent to organization

Organization Flow:
1. Views all leave requests
2. Reviews employee leave
3. Approves or Rejects
4. Employee notified via email
```

---

### **Phase 7: Productivity Analysis**

#### Step 10: Work Productivity Reports
```
Organization Dashboard → Productivity Analytics

System Analyzes:
├── Apps used by employee
├── Websites visited
├── Time spent on each
├── Productive vs Non-productive apps
└── Daily/Weekly/Monthly trends

Classification:
✅ Productive: VS Code, Microsoft Word, Slack
❌ Non-Productive: Facebook, YouTube, Games

Generates:
- Productivity Score (0-100%)
- Time distribution charts
- Employee rankings
- Detailed reports
```

**How Productivity is Calculated:**
```python
# Algorithm in views.py

total_time = sum of all app usage time
productive_time = sum of productive apps time
non_productive_time = sum of non-productive apps time

productivity_score = (productive_time / total_time) * 100

Example:
Total: 8 hours (480 minutes)
Productive: 6 hours (360 minutes)
Non-Productive: 2 hours (120 minutes)

Score = (360 / 480) * 100 = 75%
```

---

### **Phase 8: Video Conferencing**

#### Step 11: Team Meetings
```
Organization Dashboard → Create Meeting

Meeting Setup:
1. Meeting name
2. Date and time
3. Select project group
4. Generate meeting link

Video App (localhost:3000):
├── Multiple participants join
├── Video/Audio streaming (WebRTC)
├── Screen sharing
├── Text chat
├── Recording capability
└── Download recordings
```

**Technical Flow:**
```
Browser → WebRTC Connection → Socket.io Server → Other Participants

Features:
- Peer-to-peer video/audio
- Real-time communication
- No external service needed
- Runs on local server
```

---

### **Phase 9: Notifications & Alerts**

#### Step 12: Organization Notices
```
Organization can:
1. Create notices/announcements
2. Post to all employees
3. Schedule notices

Examples:
- "Company holiday on Monday"
- "New policy update"
- "Team meeting at 3 PM"

Employees:
- View notices in their portal
- Receive email notifications
```

---

## 🔐 Security Features

### **Authentication Flow:**
```
1. User Registration → Email verified with OTP
2. User Login → Password checked against database
3. Session Created → Stored in server
4. Protected Pages → Login required to access
5. Logout → Session destroyed
```

### **Password Security:**
```python
# Passwords are NOT stored in plain text
# They are hashed before saving

Registration:
plain_password = "mypassword123"
hashed = hash_function(plain_password)
# Stored: "8d969eef6ecad3c29a3a629280e686cf"

Login:
entered_password = "mypassword123"
hashed_entered = hash_function(entered_password)
if hashed_entered == stored_hash:
    login_success()
```

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      COMPLETE DATA FLOW                     │
└─────────────────────────────────────────────────────────────┘

Desktop App (Employee Computer)
        │
        ├─── Monitors Activity ───┐
        │                         │
        ↓                         ↓
[Active Window]          [Screenshots]
[Time Tracking]          [Power Status]
        │                         │
        └──────────┬──────────────┘
                   ↓
        HTTP POST to Django API
        /api/monitoring/
                   ↓
        ┌──────────────────┐
        │  Django Backend  │
        │                  │
        │  • Receives data │
        │  • Validates     │
        │  • Processes     │
        │  • Stores in DB  │
        └────────┬─────────┘
                 ↓
        ┌────────────────┐
        │   PostgreSQL   │
        │                │
        │  Tables:       │
        │  • Employee    │
        │  • Monitoring  │
        │  • Attendance  │
        │  • Projects    │
        │  • Tasks       │
        └────────┬───────┘
                 ↓
        Organization Dashboard
                 ↓
        [View Reports & Analytics]
```

---

## 🎨 User Interfaces

### **Organization Dashboard:**
```
┌─────────────────────────────────────────────┐
│  MyRemoteDesk - Organization Dashboard      │
├─────────────────────────────────────────────┤
│                                             │
│  📊 Overview                                │
│  ├─ Total Employees: 25                     │
│  ├─ Active Now: 18                          │
│  ├─ Projects: 5                             │
│  └─ Pending Leaves: 3                       │
│                                             │
│  🔗 Quick Actions                           │
│  [Add Employee] [Create Project]            │
│  [View Reports] [Approve Leaves]            │
│                                             │
│  📈 Recent Activity                         │
│  • John logged in at 9:00 AM                │
│  • Sarah completed task: Homepage Design    │
│  • Mike applied for leave (Dec 15-17)       │
│                                             │
└─────────────────────────────────────────────┘
```

### **Employee Dashboard:**
```
┌─────────────────────────────────────────────┐
│  MyRemoteDesk - Employee Portal             │
├─────────────────────────────────────────────┤
│                                             │
│  👤 Welcome, John Doe                       │
│                                             │
│  📋 My Tasks (5)                            │
│  ├─ [⬜] Design homepage wireframe          │
│  ├─ [✅] Update user profile API            │
│  ├─ [⬜] Fix login bug                      │
│  └─ [⬜] Write documentation                │
│                                             │
│  🗓️ My Attendance                           │
│  Today: Login 9:00 AM | Working: 6h 30m     │
│                                             │
│  📢 Notices (2 new)                         │
│  • Team meeting tomorrow at 3 PM            │
│  • Holiday on Friday                        │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Technical Stack Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Django 3.2 + Python | Web server, API, business logic |
| **Database** | PostgreSQL | Store all data |
| **Frontend** | HTML, CSS, Bootstrap 5, JavaScript | User interfaces |
| **Desktop App** | Electron + Node.js + Python | Employee monitoring client |
| **Video App** | Node.js + Socket.io + WebRTC | Video conferencing |
| **Email** | Gmail SMTP | Send notifications |
| **Charts** | Plotly, Matplotlib | Data visualization |

---

## 🔄 Complete Use Case Example

### **Real-World Scenario:**

```
Day 1 - Organization Setup:
├─ 9:00 AM: TechCorp registers on MyRemoteDesk
├─ 9:15 AM: Verifies email with OTP
├─ 9:20 AM: Logs into dashboard
├─ 9:30 AM: Adds 10 employees
├─ 10:00 AM: Employees receive login credentials via email
└─ 10:30 AM: Creates project "E-commerce Website"

Day 2 - Employee Onboarding:
├─ 9:00 AM: John (employee) downloads desktop app
├─ 9:05 AM: Installs and logs in
├─ 9:10 AM: Desktop app starts monitoring
├─ 9:15 AM: John opens his employee portal
├─ 9:20 AM: Sees assigned tasks
└─ 9:30 AM: Starts working on "Design Homepage"

Throughout the Day:
├─ Desktop app tracks:
│   ├─ 6 hours on VS Code (productive)
│   ├─ 1 hour on Slack (communication)
│   ├─ 30 min on Chrome/Documentation (productive)
│   └─ 30 min on breaks
├─ Screenshots captured every 10 minutes
└─ Data sent to server continuously

Day 3 - Management:
├─ 9:00 AM: TechCorp logs in
├─ 9:05 AM: Views productivity dashboard
├─ 9:10 AM: Sees John's productivity: 85%
├─ 9:15 AM: Reviews screenshots
├─ 9:20 AM: Checks attendance logs
└─ 9:30 AM: Creates team meeting for 3 PM

3:00 PM - Video Meeting:
├─ Meeting link shared
├─ Team joins video conference
├─ Discussion about project progress
├─ Screen sharing of designs
└─ Meeting recorded for absent members
```

---

## 📈 Key Features Explained

### **1. Real-Time Monitoring**
- Tracks applications as employee uses them
- Captures active window title
- Records exact time spent
- Updates server every few minutes

### **2. Screenshot Monitoring**
- Takes periodic screenshots (configurable interval)
- Stores as base64 in database
- Organization can review later
- Privacy settings can be adjusted

### **3. Productivity Classification**
```python
PRODUCTIVE_APPS = [
    'Visual Studio Code', 'Microsoft Word',
    'Excel', 'PowerPoint', 'Slack', 'Teams'
]

NON_PRODUCTIVE_APPS = [
    'Facebook', 'YouTube', 'Netflix',
    'Games', 'Social Media'
]

# Auto-categorizes and generates reports
```

### **4. Attendance Automation**
- No manual check-in needed
- Desktop app login = attendance marked
- Tracks exact hours worked
- Calculates overtime automatically

### **5. Project Tracking**
- Kanban-style boards
- Drag-and-drop tasks
- Progress visualization
- Gantt charts for timelines

---

## 🎯 Benefits

### **For Organizations:**
✅ Monitor remote team productivity  
✅ Track time and attendance automatically  
✅ Manage projects effectively  
✅ Data-driven decision making  
✅ Ensure accountability  
✅ Improve team efficiency  

### **For Employees:**
✅ Clear task visibility  
✅ Easy leave application  
✅ View own productivity  
✅ Join video meetings  
✅ Receive notifications  
✅ Track attendance  

---

## 🔍 Where Data is Stored

```
PostgreSQL Database Tables:

1. Organization
   - Org details, credentials

2. Employee
   - Employee info, linked to organization

3. AttendanceLogs
   - Login/logout times, locations

4. WorkProductivityDataset
   - App usage, websites, time spent

5. ScreenShotsMonitoring
   - Screenshot images with timestamps

6. Project
   - Project details

7. Board
   - Project boards (To Do, In Progress, etc.)

8. Task
   - Individual tasks, assignments

9. Leaves
   - Leave applications, status

10. OrganizationNews
    - Notices and announcements

11. Meeting
    - Video meeting details
```

---

## 🚀 System Requirements

**For Django Web App:**
- Python 3.11+
- PostgreSQL 12+
- 2GB RAM minimum
- Modern web browser

**For Desktop Monitoring App:**
- Windows 10/11, macOS 10.14+, or Linux
- Node.js 14+
- Python 3.8+
- 100MB disk space
- Internet connection

**For Video App:**
- Modern browser with WebRTC support
- Webcam and microphone
- Good internet connection

---

## 📚 Summary

**MyRemoteDesk is a complete remote work management solution that:**

1. ✅ **Monitors** - Tracks employee activity via desktop app
2. ✅ **Manages** - Projects, tasks, teams
3. ✅ **Analyzes** - Productivity reports and analytics
4. ✅ **Communicates** - Email notifications, video meetings
5. ✅ **Records** - Attendance, screenshots, time logs
6. ✅ **Organizes** - Leave management, notices

**The system creates transparency and accountability in remote work while providing valuable insights for better management decisions.**

---

## 🎓 Next Steps to Understand Better

1. **Try it yourself:**
   - Register as an organization
   - Add a test employee
   - Install desktop app
   - Create a project
   - View reports

2. **Explore the code:**
   - `app/views.py` - All business logic
   - `app/models.py` - Database structure
   - Desktop app - `MyRemoteDeskDesktopApp/`

3. **Read the database:**
   ```bash
   psql -U postgres -d remote_monitoring
   \dt  # List all tables
   SELECT * FROM app_employee;  # View employees
   ```

---

**This is how MyRemoteDesk works! Any specific feature you'd like me to explain in more detail?** 🚀

