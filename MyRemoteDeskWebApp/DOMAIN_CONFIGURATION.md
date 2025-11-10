# 🌐 Domain Configuration Guide

## Where Domains Are Configured

### 1. **ALLOWED_HOSTS** (settings.py)
**Location:** `MyRemoteDesk/settings.py` line 32

**Current Setting:**
```python
ALLOWED_HOSTS = ['*']
```

**For Production:**
```python
ALLOWED_HOSTS = [
    'yourdomain.com',
    'www.yourdomain.com',
    'localhost',
    '127.0.0.1',
]
```

**For Development:**
```python
ALLOWED_HOSTS = ['*']  # Keep this during development
```

---

### 2. **Database Host** (settings.py)
**Location:** `MyRemoteDesk/settings.py` line 89

**Current Setting:**
```python
'HOST': 'localhost',  # PostgreSQL database server
'PORT': '5432',
```

**For Production with Remote Database:**
```python
'HOST': 'your-db-server.com',  # or IP address
'PORT': '5432',
```

---

### 3. **Email Domain** (settings.py)
**Location:** `MyRemoteDesk/settings.py` lines 150-160

**Current Setting:**
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

**For Production with Real Email:**
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # Email server domain
EMAIL_USE_TLS = True
EMAIL_PORT = 587
EMAIL_HOST_USER = "your_email@yourdomain.com"
EMAIL_HOST_PASSWORD = "your_password"
```

---

### 4. **Application Base URL** (For Email Links)
**Not currently configured** - To add this feature:

Add to `settings.py`:
```python
# Base URL for the application (used in email links)
SITE_URL = 'http://localhost:8000'  # Development
# SITE_URL = 'https://yourdomain.com'  # Production
```

Then in your views, use:
```python
from django.conf import settings

verification_link = f"{settings.SITE_URL}/VerifyEmail?token={token}"
```

---

## 🚀 Quick Setup for Different Environments

### **Development (Current Setup)**
```python
DEBUG = True
ALLOWED_HOSTS = ['*']
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DATABASES = {
    'default': {
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

**Access at:**
- http://localhost:8000
- http://127.0.0.1:8000

---

### **Production Setup**
```python
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_HOST_USER = 'noreply@yourdomain.com'

# Add SITE_URL
SITE_URL = 'https://yourdomain.com'

# Add CSRF settings
CSRF_TRUSTED_ORIGINS = ['https://yourdomain.com', 'https://www.yourdomain.com']

# Add security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

**Access at:**
- https://yourdomain.com

---

## 📝 How to Change Your Domain

### Step 1: Buy a Domain
- GoDaddy, Namecheap, Google Domains, etc.
- Example: `myremotedesk.com`

### Step 2: Update settings.py
```python
ALLOWED_HOSTS = ['myremotedesk.com', 'www.myremotedesk.com']
SITE_URL = 'https://myremotedesk.com'
```

### Step 3: Configure Web Server (Nginx/Apache)
```nginx
server {
    listen 80;
    server_name myremotedesk.com www.myremotedesk.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Step 4: Add SSL Certificate (Let's Encrypt)
```bash
sudo certbot --nginx -d myremotedesk.com -d www.myremotedesk.com
```

---

## 🔧 Current Application URLs

Your application is currently accessible at:

**Web Application:**
- http://localhost:8000 (main site)
- http://127.0.0.1:8000 (same as above)

**API Endpoints:**
All paths from `MyRemoteDesk/urls.py`:
- http://localhost:8000/SignUpOrg (Organization Registration)
- http://localhost:8000/LoginOrg (Organization Login)
- http://localhost:8000/LoginUser (Employee Login)
- http://localhost:8000/VerifyEmail (Email Verification)
- http://localhost:8000/admin (Django Admin Panel)

**Video Conferencing:**
- http://localhost:3000

**Desktop App:**
- Electron GUI (no domain needed)

---

## 🌍 Deployment Options

### Option 1: Traditional Server
1. **VPS:** DigitalOcean, Linode, AWS EC2
2. **Domain:** Point to server IP
3. **Web Server:** Nginx + Gunicorn
4. **Database:** PostgreSQL on same server or managed service

### Option 2: Platform as a Service (PaaS)
1. **Heroku:** Easy deployment
2. **PythonAnywhere:** Simple Python hosting
3. **Railway:** Modern deployment platform
4. **Render:** Free tier available

### Option 3: Cloud Providers
1. **AWS:** Full control, scalable
2. **Google Cloud:** App Engine
3. **Azure:** App Service

---

## 📧 Email Domain Configuration

If using your own domain for emails:

### Gmail SMTP (Easiest)
```python
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_HOST_USER = 'yourapp@gmail.com'
```

### Custom Domain Email
```python
EMAIL_HOST = 'smtp.yourdomain.com'
EMAIL_HOST_USER = 'noreply@yourdomain.com'
```

### Third-Party Email Services
- **SendGrid:** High deliverability
- **Mailgun:** Developer-friendly
- **AWS SES:** Low cost, reliable

---

## ✅ Quick Reference

| Setting | Current | Production Example |
|---------|---------|-------------------|
| Main Domain | `localhost:8000` | `myremotedesk.com` |
| ALLOWED_HOSTS | `['*']` | `['myremotedesk.com']` |
| Database Host | `localhost` | `db.myremotedesk.com` |
| Email Domain | Console (development) | `smtp.gmail.com` |
| Video App | `localhost:3000` | `video.myremotedesk.com` |

---

## 🔍 Check Current Configuration

Run this in Django shell to see current settings:
```bash
python manage.py shell

>>> from django.conf import settings
>>> print("Allowed Hosts:", settings.ALLOWED_HOSTS)
>>> print("Database Host:", settings.DATABASES['default']['HOST'])
>>> print("Email Backend:", settings.EMAIL_BACKEND)
>>> print("Debug Mode:", settings.DEBUG)
```

---

## 📞 Need Help?

For production deployment assistance:
1. Check Django deployment checklist: `python manage.py check --deploy`
2. Review security settings
3. Test email configuration
4. Configure domain DNS records
5. Set up SSL certificate

---

**For now, keep using `localhost:8000` for development! When you're ready to deploy, update these settings accordingly.**

