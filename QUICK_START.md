# 🚀 MyRemoteDesk - Quick Start Guide

## ⚡ Fastest Way to Start

### First Time Setup (Run Once)
```bash
./initial_setup.sh
```

### Start All Services (Every Time)
```bash
./start_all_services.sh
```

---

## 📋 Manual Commands

### Initial Setup (First Time Only)

#### 1. Create Database
```bash
psql -U postgres
CREATE DATABASE remote_monitoring;
\q
```

#### 2. Setup Django Web App
```bash
cd MyRemoteDeskWebApp
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

#### 3. Setup Video App
```bash
cd MyRemoteDeskVideoApp
npm install
```

#### 4. Setup Desktop App
```bash
cd MyRemoteDeskDesktopApp
npm install
```

---

## 🏃 Running the Application

### Option 1: Automated (Recommended)
```bash
./start_all_services.sh
```

### Option 2: Manual (Run each in separate terminal)

**Terminal 1 - Django Web App:**
```bash
cd MyRemoteDeskWebApp
source venv/bin/activate  # if using venv
python manage.py runserver
```

**Terminal 2 - Video App:**
```bash
cd MyRemoteDeskVideoApp
npm start
```

**Terminal 3 - Desktop App:**
```bash
cd MyRemoteDeskDesktopApp
npm start
```

---

## 🌐 Access URLs

| Service | URL |
|---------|-----|
| Web Application | http://localhost:8000 |
| Admin Panel | http://localhost:8000/admin |
| Video Conferencing | http://localhost:3000 |

---

## 📊 Database Configuration

Already configured in `settings.py`:
- **Database:** remote_monitoring
- **User:** postgres
- **Password:** stali
- **Host:** localhost
- **Port:** 5432

---

## 🛠️ Common Commands

### Django Commands
```bash
# Create new migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start server
python manage.py runserver

# Start server on custom port
python manage.py runserver 8080
```

### Database Commands
```bash
# Connect to database
psql -U postgres -d remote_monitoring

# Backup database
pg_dump -U postgres remote_monitoring > backup.sql

# Restore database
psql -U postgres remote_monitoring < backup.sql

# Drop database (careful!)
psql -U postgres -c "DROP DATABASE remote_monitoring;"
```

---

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### PostgreSQL Not Running
```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql

# Check status
pg_isready
```

### Reset Database
```bash
cd MyRemoteDeskWebApp
python manage.py flush  # Deletes all data
python manage.py migrate
python manage.py createsuperuser
```

### Node Modules Issues
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

---

## 📝 Important Notes

1. **Always start PostgreSQL first** before running the Django app
2. **Use virtual environment** for Python packages (recommended)
3. **Don't commit sensitive data** like passwords or secret keys
4. **For production:** Set `DEBUG = False` in settings.py
5. **Email configuration** is optional but required for notifications

---

## 🎯 Getting Started Flow

1. ✅ Run initial setup: `./initial_setup.sh`
2. ✅ Start all services: `./start_all_services.sh`
3. ✅ Open browser: http://localhost:8000
4. ✅ Register your organization
5. ✅ Add employees
6. ✅ Create projects
7. ✅ Start monitoring!

---

## 📚 More Information

For detailed documentation, see:
- **SETUP_GUIDE.md** - Complete setup instructions
- **README.md** - Project overview and features

---

## 🆘 Need Help?

Check the detailed **SETUP_GUIDE.md** for:
- Prerequisites
- Detailed installation steps
- Email configuration
- Security settings
- Production deployment
- Complete troubleshooting guide

---

**Happy Monitoring! 🎉**

