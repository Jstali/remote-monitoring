# 🏗️ MyRemoteDesk - System Architecture & Workflow

## 📊 System Overview

MyRemoteDesk is a complete remote employee monitoring and management platform consisting of three main components that work together to provide comprehensive workspace management.

```
┌─────────────────────────────────────────────────────────────────┐
│                    MyRemoteDesk Platform                        │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│   Django Web     │   │  Video Meeting   │   │  Desktop Monitor │
│   Application    │   │   Application    │   │   Application    │
│                  │   │                  │   │                  │
│  Port: 8000      │   │  Port: 3000      │   │  Electron GUI    │
│  Backend: Python │   │  Node.js/Socket  │   │  Python Scripts  │
│  Frontend: HTML  │   │  WebRTC          │   │  Node.js/Electron│
└────────┬─────────┘   └────────┬─────────┘   └────────┬─────────┘
         │                      │                      │
         └──────────────────────┼──────────────────────┘
                                │
                    ┌───────────▼──────────┐
                    │  PostgreSQL Database │
                    │                      │
                    │  remote_monitoring   │
                    └──────────────────────┘
```

---

## 🧩 Component Details

### 1️⃣ Django Web Application (Backend & Admin Portal)

**Technology Stack:**
- Python 3.8+
- Django 3.0.8
- PostgreSQL (psycopg2)
- HTML, CSS, Bootstrap 5

**Port:** 8000

**Key Features:**
- Employee Management (CRUD operations)
- Organization Dashboard
- Project Management System
- Task Assignment & Tracking
- Attendance & Leave Management
- Notice Board & Notifications
- Email Service Integration
- Admin Panel
- RESTful APIs for Desktop App

**Database Models:**
- Users (Organizations & Employees)
- Projects & Boards
- Tasks & Assignments
- Attendance Logs
- Leave Applications
- Notifications
- Productivity Data
- Screenshots & Monitoring Data

---

### 2️⃣ Video Conferencing Application

**Technology Stack:**
- Node.js
- Express.js
- Socket.io
- WebRTC

**Port:** 3000

**Key Features:**
- Multi-party Video Conferencing
- Screen Sharing
- Audio/Video Controls
- Real-time Chat
- Meeting Recording
- Download Recordings

**Use Cases:**
- Team Meetings
- Project Discussions
- Daily Stand-ups
- Remote Interviews

---

### 3️⃣ Desktop Monitoring Application

**Technology Stack:**
- Electron.js (GUI)
- Python (Monitoring Scripts)
- Node.js (Backend Communication)
- MySQL Connector (for data sync)

**Key Features:**
- Application Usage Tracking
- Website Activity Monitoring
- Screenshot Capture
- Power Status Monitoring
- Automatic Attendance Logging
- Location & IP Tracking
- Productivity Analysis

**Monitoring Capabilities:**
- Active Window Detection
- Time Tracking per Application
- Idle Time Detection
- Login/Logout Events
- System Activity Logs

---

## 🔄 System Workflow

### User Flows

#### Organization/Admin Flow:
```
1. Register Organization
   ↓
2. Login to Web Portal (localhost:8000)
   ↓
3. Add Employees
   ↓
4. Create Projects & Assign Tasks
   ↓
5. Monitor Employee Activities
   ↓
6. Review Productivity Reports
   ↓
7. Approve/Reject Leave Requests
   ↓
8. Create Video Meetings
```

#### Employee Flow:
```
1. Register as Employee
   ↓
2. Download & Install Desktop App
   ↓
3. Login via Desktop App
   ↓
4. Desktop App Starts Monitoring
   ↓
5. Access Web Portal for Tasks
   ↓
6. Mark Tasks as Complete
   ↓
7. Join Video Meetings
   ↓
8. Apply for Leaves
```

---

## 🗄️ Database Schema Overview

### Core Tables:

**1. User Management**
- `auth_user` - Django default users
- `app_employee` - Employee profiles
- `app_organization` - Organization profiles

**2. Project Management**
- `app_project` - Projects
- `app_board` - Project boards
- `app_task` - Tasks
- `app_assignment` - Task assignments

**3. Monitoring**
- `app_attendancelogs` - Login/logout logs
- `app_workproductivitydataset` - Productivity data
- `app_screenshot` - Screenshot records

**4. Leave Management**
- `app_leaves` - Leave applications

**5. Notifications**
- `app_organizationnews` - Organization notices

---

## 🔐 Data Flow & Communication

### 1. Desktop App → Django Backend

```
Desktop App (Electron)
     ↓
Python Scripts (Monitoring)
     ↓
HTTP POST Requests (Axios)
     ↓
Django REST API
     ↓
PostgreSQL Database
```

**Data Sent:**
- Active window information
- Application usage time
- Screenshots (Base64)
- Login/logout events
- System information
- Location data

### 2. Web Portal ↔ Django Backend

```
User Browser
     ↓
Django Views & Templates
     ↓
Django ORM
     ↓
PostgreSQL Database
```

**Operations:**
- CRUD for employees, projects, tasks
- Authentication & Authorization
- Report generation
- Dashboard data

### 3. Video App ↔ Users

```
User Browser
     ↓
WebRTC Peer Connection
     ↓
Socket.io Server
     ↓
Other Participants
```

**Real-time Communication:**
- Video/Audio streams
- Chat messages
- Screen sharing
- Connection management

---

## 🔌 API Endpoints (Django Backend)

### Authentication
- `POST /register/` - User registration
- `POST /login/` - User login
- `POST /logout/` - User logout
- `POST /forgot-password/` - Password reset

### Employee Management
- `GET /employees/` - List all employees
- `POST /employees/add/` - Add new employee
- `PUT /employees/<id>/update/` - Update employee
- `DELETE /employees/<id>/delete/` - Delete employee

### Project Management
- `GET /projects/` - List projects
- `POST /projects/create/` - Create project
- `POST /tasks/assign/` - Assign task

### Monitoring
- `POST /attendance/log/` - Log attendance
- `POST /screenshots/upload/` - Upload screenshot
- `GET /productivity/<employee_id>/` - Get productivity data

### Leave Management
- `POST /leave/apply/` - Apply for leave
- `PUT /leave/<id>/approve/` - Approve leave
- `PUT /leave/<id>/reject/` - Reject leave

---

## 🚀 Deployment Architecture

### Development Environment (Current):
```
localhost:8000  → Django Web App
localhost:3000  → Video App
Desktop GUI     → Electron App
localhost:5432  → PostgreSQL
```

### Production Environment (Recommended):

```
┌──────────────────────────────────────────┐
│           Load Balancer (Nginx)          │
│              (Port 80/443)               │
└─────────┬──────────────────┬─────────────┘
          │                  │
┌─────────▼─────────┐  ┌────▼──────────────┐
│  Django Web App   │  │  Video App Server │
│  (Gunicorn/uWSGI) │  │   (Node.js)       │
│  yourdomain.com   │  │  video.domain.com │
└─────────┬─────────┘  └───────────────────┘
          │
┌─────────▼─────────┐
│  PostgreSQL DB    │
│  (Production)     │
└───────────────────┘

Desktop Clients → HTTPS → Django Backend
```

---

## 🛡️ Security Considerations

### Current Implementation:
- Django CSRF Protection
- Session-based Authentication
- Password Hashing (Django default)
- SQL Injection Protection (ORM)

### Production Requirements:
- ✅ HTTPS/SSL Certificates
- ✅ Environment Variables for Secrets
- ✅ Rate Limiting
- ✅ CORS Configuration
- ✅ Firewall Rules
- ✅ Regular Security Updates
- ✅ Database Backups
- ✅ Input Validation
- ✅ XSS Protection
- ✅ Secure Headers

---

## 📈 Scalability Considerations

### Current Limitations:
- Single server deployment
- SQLite/PostgreSQL single instance
- No caching layer
- Synchronous processing

### Scaling Strategy:

**Phase 1: Optimize Current Setup**
- Add Redis for caching
- Implement Celery for async tasks
- Optimize database queries
- Add database indexing

**Phase 2: Horizontal Scaling**
- Multiple Django app servers
- Load balancer (Nginx/HAProxy)
- Database replication
- CDN for static files

**Phase 3: Microservices (If needed)**
- Separate monitoring service
- Separate video service
- API Gateway
- Message Queue (RabbitMQ/Kafka)

---

## 📊 Monitoring & Logging

### Application Monitoring:
- Django Debug Toolbar (Development)
- Application logs
- Error tracking (Sentry recommended)
- Performance monitoring

### System Monitoring:
- Server resources (CPU, RAM, Disk)
- Database performance
- Network traffic
- Response times

---

## 🔄 Backup & Recovery

### Database Backups:
```bash
# Daily backup
pg_dump -U postgres remote_monitoring > backup_$(date +%Y%m%d).sql

# Restore
psql -U postgres remote_monitoring < backup_20231107.sql
```

### Application Backups:
- Source code (Git repository)
- Media files (uploaded screenshots, etc.)
- Configuration files
- SSL certificates

---

## 📞 Integration Points

### Email Service:
- Gmail SMTP
- SendGrid
- AWS SES
- Custom SMTP

### Cloud Storage (Optional):
- AWS S3 (screenshots, recordings)
- Google Cloud Storage
- Azure Blob Storage

### Analytics (Optional):
- Google Analytics
- Custom dashboards
- Export to Excel/CSV

---

## 🎯 Key Metrics Tracked

1. **Employee Productivity**
   - Active time vs. idle time
   - Application usage patterns
   - Task completion rate

2. **Attendance**
   - Login/logout times
   - Working hours
   - Leave patterns

3. **Project Progress**
   - Task completion timeline
   - Project milestones
   - Team performance

4. **System Usage**
   - Most used applications
   - Website categories
   - Peak activity hours

---

## 🔮 Future Enhancements

- [ ] Mobile application (React Native)
- [ ] Real-time notifications (WebSocket)
- [ ] AI-powered productivity insights
- [ ] Facial recognition for attendance
- [ ] Time zone support
- [ ] Multi-language support
- [ ] Advanced reporting & analytics
- [ ] Integration with third-party tools (Slack, Jira)
- [ ] Browser extension for web monitoring
- [ ] Automated screenshot analysis

---

**For implementation details, see:**
- **QUICK_START.md** - Quick reference
- **SETUP_GUIDE.md** - Complete setup instructions
- **README.md** - Project overview

