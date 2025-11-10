# MyRemoteDesk - Complete Setup & Running Guide

## 📋 Prerequisites

Before running this application, ensure you have the following installed on your system:

### Required Software:
1. **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
2. **Node.js 14+** and **npm** - [Download Node.js](https://nodejs.org/)
3. **PostgreSQL 12+** - [Download PostgreSQL](https://www.postgresql.org/download/)
4. **Git** (optional, for version control)

### For macOS users:
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install PostgreSQL
brew install postgresql

# Start PostgreSQL service
brew services start postgresql
```

---

## 🗄️ STEP 1: Database Setup (PostgreSQL)

### 1.1 Start PostgreSQL Service
```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql

# Windows
# Start PostgreSQL service from Services panel
```

### 1.2 Create Database
```bash
# Access PostgreSQL shell
psql -U postgres

# Inside PostgreSQL shell, run:
CREATE DATABASE remote_monitoring;

# Create user (if needed)
CREATE USER postgres WITH PASSWORD 'stali';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE remote_monitoring TO postgres;

# Exit PostgreSQL shell
\q
```

### 1.3 Verify Database Connection
```bash
psql -U postgres -d remote_monitoring -h localhost -p 5432
```

---

## 🌐 STEP 2: Django Web Application Setup

### 2.1 Navigate to Web App Directory
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskWebApp"
```

### 2.2 Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 2.3 Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** If you encounter issues with `pywin32` packages on macOS/Linux, remove them from requirements.txt:
```bash
# Edit requirements.txt and remove these lines:
# pywin32==300
# pywin32-ctypes==0.2.0
# uiautomation==2.0.16
```

### 2.4 Configure Database Settings
The database is already configured in `MyRemoteDesk/settings.py`:
- Database: `remote_monitoring`
- User: `postgres`
- Password: `stali`
- Host: `localhost`
- Port: `5432`

### 2.5 Run Database Migrations
```bash
# Create migration files
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate
```

### 2.6 Create Superuser (Admin Account)
```bash
python manage.py createsuperuser

# Follow the prompts:
# - Username: (your choice)
# - Email: (your email)
# - Password: (your password)
```

### 2.7 Configure Email Settings (Optional)
Edit `MyRemoteDesk/settings.py` to configure email service:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # or your email provider
EMAIL_USE_TLS = True
EMAIL_PORT = 587
EMAIL_HOST_USER = "your_email@example.com"
EMAIL_HOST_PASSWORD = "your_email_password"
```

### 2.8 Run Django Development Server
```bash
python manage.py runserver

# Server will start at: http://localhost:8000
```

### 2.9 Access Web Application
- **Frontend:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin
- **Login:** Use the superuser credentials you created

---

## 🖥️ STEP 3: Desktop Application Setup (Electron)

### 3.1 Open New Terminal and Navigate to Desktop App
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskDesktopApp"
```

### 3.2 Install Node.js Dependencies
```bash
npm install
```

**Note:** The desktop app uses an older version of Electron. You might see deprecation warnings, but the app should still work.

### 3.3 Install Python Dependencies for Desktop App
The desktop app uses Python scripts for monitoring. Ensure these are installed:
```bash
pip install pillow psutil python-getwindow pygetwindow
```

### 3.4 Configure Desktop App Settings
Edit `gui/linkers/app.js` and `gui/linkers/login.js` if needed to ensure they point to your web app URL:
```javascript
// Should point to: http://localhost:8000
```

### 3.5 Run Desktop Application
```bash
npm start
```

The Electron desktop app will launch with a GUI for employee monitoring.

---

## 📹 STEP 4: Video Conferencing App Setup (Node.js)

### 4.1 Open New Terminal and Navigate to Video App
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskVideoApp"
```

### 4.2 Install Node.js Dependencies
```bash
npm install
```

### 4.3 Run Video Application
```bash
npm start

# Server will start at: http://localhost:3000
```

### 4.4 Access Video App
Open your browser and navigate to:
- **Video Conferencing:** http://localhost:3000

---

## 🚀 Complete Running Order

### Start All Services in This Order:

#### Terminal 1 - Database
```bash
# Ensure PostgreSQL is running
brew services start postgresql  # macOS
# or
sudo systemctl start postgresql  # Linux
```

#### Terminal 2 - Django Web App
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskWebApp"
source venv/bin/activate  # if using virtual environment
python manage.py runserver
```

#### Terminal 3 - Video App
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskVideoApp"
npm start
```

#### Terminal 4 - Desktop App
```bash
cd "/Users/stalin_j/remote monitoring/MyRemoteDesk-Complete-Workspace-Integrated-Platform/MyRemoteDeskDesktopApp"
npm start
```

---

## 🌟 Application URLs

| Service | URL | Description |
|---------|-----|-------------|
| Django Web App | http://localhost:8000 | Main web application |
| Admin Panel | http://localhost:8000/admin | Django admin interface |
| Video Conferencing | http://localhost:3000 | Video meeting app |
| Desktop App | Electron GUI | Employee monitoring client |

---

## 📱 Application Features

### A) Employee Management System
- Login, Register, Forgot Password, OTP Verification
- Add, view, update, delete employees
- Separate dashboards for Organization & Employee
- Notice creation and notifications
- Email notifications for all activities

### B) Employee Monitoring System
- App/Website usage tracking
- Screenshot monitoring
- Power monitoring
- Productivity analysis
- Statistical analysis with detailed reports

### C) Project Management System
- Create projects and boards
- Assign/unassign employees
- Task creation and assignment
- Progress tracking dashboard
- Gantt chart visualization
- Email notifications for project events

### D) Attendance & Leave Management
- Automatic attendance logging
- Login/logout time tracking
- Location and IP address capture
- Leave application system
- Approve/reject leave requests
- Date-filtered attendance reports

### E) Group Video Conferencing
- Create video meetings for project groups
- Video/audio controls
- Screen sharing
- In-meeting chat
- Meeting recording and download

---

## 🔧 Troubleshooting

### PostgreSQL Connection Issues
```bash
# Check if PostgreSQL is running
brew services list | grep postgresql  # macOS
sudo systemctl status postgresql      # Linux

# Reset PostgreSQL password if needed
psql -U postgres
ALTER USER postgres PASSWORD 'stali';
```

### Port Already in Use
```bash
# Kill process using port 8000 (Django)
lsof -ti:8000 | xargs kill -9

# Kill process using port 3000 (Video App)
lsof -ti:3000 | xargs kill -9
```

### Python Package Installation Issues
```bash
# Upgrade pip
pip install --upgrade pip

# Install packages one by one if bulk installation fails
pip install Django==3.0.8
pip install psycopg2-binary==2.9.3
# ... etc
```

### Node.js Dependencies Issues
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database Migration Errors
```bash
# Reset migrations (WARNING: This will delete all data)
python manage.py migrate --fake app zero
python manage.py migrate --fake
python manage.py migrate
```

---

## 📊 Default Credentials

After setup, create your accounts through the registration page or use the superuser account you created for admin access.

---

## 🔒 Security Notes

⚠️ **Important for Production:**
1. Change `SECRET_KEY` in `settings.py`
2. Set `DEBUG = False` in production
3. Configure proper `ALLOWED_HOSTS`
4. Use environment variables for sensitive data
5. Enable HTTPS
6. Use strong passwords
7. Configure proper CORS settings

---

## 📝 Additional Configuration

### Email Service Setup (Gmail Example)
1. Enable 2-factor authentication in Gmail
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Update settings.py with your app password

### Custom Domain Setup
Update `ALLOWED_HOSTS` in settings.py:
```python
ALLOWED_HOSTS = ['yourdomain.com', 'localhost', '127.0.0.1']
```

---

## 📞 Support

For issues or questions, refer to:
- Project Documentation
- Django Documentation: https://docs.djangoproject.com/
- Electron Documentation: https://www.electronjs.org/docs
- Node.js Documentation: https://nodejs.org/docs

---

## ✅ Quick Start Checklist

- [ ] PostgreSQL installed and running
- [ ] Database `remote_monitoring` created
- [ ] Python 3.8+ installed
- [ ] Node.js 14+ installed
- [ ] Virtual environment created (optional but recommended)
- [ ] Python dependencies installed
- [ ] Database migrations completed
- [ ] Superuser created
- [ ] Django server running on port 8000
- [ ] Video app dependencies installed
- [ ] Video app running on port 3000
- [ ] Desktop app dependencies installed
- [ ] Desktop app launched successfully

---

**You're all set! 🎉 Start by accessing http://localhost:8000 to register your organization and begin using MyRemoteDesk.**

