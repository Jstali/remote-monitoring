# 📧 Email Troubleshooting Guide

## Problem: Employee Emails Not Being Sent

When organization adds an employee, the system should send login credentials via email. If this isn't working, follow these steps:

---

## ✅ Quick Test

### Step 1: Run Email Test Script

```bash
cd MyRemoteDeskWebApp
source venv/bin/activate
python test_email.py
```

**Expected Output:**
```
✅ SUCCESS! Email sent successfully!
```

**If you see errors, continue reading...**

---

## 🔧 Common Issues & Fixes

### Issue 1: Wrong App Password

**Symptom:**
```
SMTPAuthenticationError: (535, 'Username and Password not accepted')
```

**Solution:**

1. **Go to Google App Passwords:**
   - Visit: https://myaccount.google.com/apppasswords
   - Login with betanxzen@gmail.com

2. **Generate New App Password:**
   - Select app: "Mail"
   - Select device: "Other" (type: Django)
   - Click "Generate"

3. **Copy the password:**
   - You'll get something like: `xsdq wauq zamd lmvn`
   - Remove ALL spaces: `xsdqwauqzamdlmvn`

4. **Update settings.py:**
   ```python
   EMAIL_HOST_PASSWORD = "xsdqwauqzamdlmvn"
   ```

5. **Restart Django server**

---

### Issue 2: 2-Step Verification Not Enabled

**Symptom:**
```
Can't access app passwords
```

**Solution:**

1. **Enable 2-Step Verification:**
   - Go to: https://myaccount.google.com/security
   - Find "2-Step Verification"
   - Click "Get Started"
   - Follow the setup process

2. **Then generate App Password** (see Issue 1)

---

### Issue 3: "Less Secure Apps" Blocking

**Symptom:**
```
SMTPAuthenticationError or connection refused
```

**Solution:**

1. Visit: https://myaccount.google.com/lesssecureapps
2. Turn ON "Allow less secure apps"

**Note:** If using 2-Step Verification, use App Password instead.

---

### Issue 4: Firewall/Network Blocking Port 587

**Symptom:**
```
TimeoutError: [Errno 60] Operation timed out
```

**Solution:**

1. **Test SMTP connection:**
   ```bash
   telnet smtp.gmail.com 587
   ```

2. **If it fails:**
   - Check firewall settings
   - Try different network
   - Check antivirus blocking SMTP

3. **Alternative: Use Port 465 (SSL)**
   ```python
   EMAIL_USE_TLS = False
   EMAIL_USE_SSL = True
   EMAIL_PORT = 465
   ```

---

### Issue 5: Invalid Recipient Email

**Symptom:**
```
Email appears to send but never arrives
```

**Solution:**

1. **Verify employee email is correct:**
   - Format: `user@domain.com`
   - No spaces
   - Valid domain

2. **Check spam folder** of recipient

3. **Test with your own email first:**
   ```python
   # In add_emp function, temporarily change:
   send_mail(subject, message, email_from, ['betanxzen@gmail.com'])
   # If this works, the issue is with recipient email
   ```

---

### Issue 6: Gmail Daily Send Limit

**Symptom:**
```
Email works sometimes but not always
```

**Solution:**

Gmail has limits:
- Free: 500 emails/day
- Google Workspace: 2000 emails/day

If you hit the limit:
1. Wait 24 hours
2. Consider using dedicated email service (SendGrid, Mailgun)

---

## 🧪 Manual Testing Methods

### Method 1: Django Shell Test

```bash
python manage.py shell
```

```python
from django.core.mail import send_mail
from django.conf import settings

# Check configuration
print("Backend:", settings.EMAIL_BACKEND)
print("Host:", settings.EMAIL_HOST)
print("Port:", settings.EMAIL_PORT)
print("User:", settings.EMAIL_HOST_USER)
print("TLS:", settings.EMAIL_USE_TLS)

# Send test email
try:
    result = send_mail(
        subject='Test from Django',
        message='If you receive this, email is working!',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=['betanxzen@gmail.com'],
        fail_silently=False
    )
    print(f"✅ Success! Sent {result} email(s)")
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {e}")
```

### Method 2: Direct Python Test

```python
import smtplib
from email.mime.text import MIMEText

# Gmail credentials
email = "betanxzen@gmail.com"
password = "xsdqwauqzamdlmvn"  # App password without spaces

# Create message
msg = MIMEText("Test email body")
msg['Subject'] = 'Test Email'
msg['From'] = email
msg['To'] = email

# Send
try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(email, password)
    server.send_message(msg)
    server.quit()
    print("✅ Email sent successfully!")
except Exception as e:
    print(f"❌ Error: {e}")
```

---

## 📋 Checklist

Go through this checklist:

- [ ] 2-Step Verification enabled on betanxzen@gmail.com
- [ ] App Password generated (not regular password)
- [ ] App password has NO spaces in settings.py
- [ ] EMAIL_HOST_USER = "betanxzen@gmail.com"
- [ ] EMAIL_HOST = "smtp.gmail.com"
- [ ] EMAIL_PORT = 587
- [ ] EMAIL_USE_TLS = True
- [ ] Django server restarted after settings change
- [ ] Firewall not blocking port 587
- [ ] Test email sends successfully (python test_email.py)
- [ ] Employee email address is valid format

---

## 🔍 Check Server Logs

When adding employee, check terminal for errors:

```bash
# You should see something like:
[07/Nov/2024 10:30:45] "POST /create-emp HTTP/1.1" 302 0

# If email fails, you'll see error details
```

---

## ✅ Verify It's Working

### Test 1: Add Test Employee

1. Login as organization
2. Add employee with YOUR email (betanxzen@gmail.com)
3. Check if you receive email
4. Check spam folder too

### Test 2: Check Message

After adding employee, you should see:
- ✅ Green message: "Employee added successfully! Login credentials sent to..."
- ⚠️ Yellow message: Shows exact error if email failed

---

## 🚨 Still Not Working?

### Alternative Solutions:

### Option 1: Use Console Email (Development)

For testing without actual emails:

```python
# In settings.py
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

Emails will print to terminal instead of sending.

### Option 2: Use Different Email Service

If Gmail doesn't work, try:

**SendGrid (Free tier: 100 emails/day):**
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'apikey'
EMAIL_HOST_PASSWORD = 'your_sendgrid_api_key'
```

**Mailgun:**
```python
EMAIL_HOST = 'smtp.mailgun.org'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'your_username@your_domain'
EMAIL_HOST_PASSWORD = 'your_mailgun_password'
```

### Option 3: Manual Credential Sharing

If email still doesn't work:
1. Employee is created in database ✅
2. Password is generated ✅
3. The warning message shows: email + password ✅
4. Manually share these credentials with employee

---

## 📊 Current Configuration

**Your current setup:**
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_USE_TLS = True
EMAIL_PORT = 587
EMAIL_HOST_USER = "betanxzen@gmail.com"
EMAIL_HOST_PASSWORD = "xsdqwauqzamdlmvn"
```

**This should work if:**
- betanxzen@gmail.com has 2-Step Verification enabled
- xsdqwauqzamdlmvn is a valid App Password
- No firewall blocking

---

## 📞 Quick Debug Commands

```bash
# 1. Test email configuration
cd MyRemoteDeskWebApp
python test_email.py

# 2. Check Django can import email settings
python manage.py shell -c "from django.conf import settings; print(settings.EMAIL_HOST_USER)"

# 3. Check network connectivity
ping smtp.gmail.com
telnet smtp.gmail.com 587

# 4. View Django logs
python manage.py runserver
# Watch terminal when adding employee
```

---

## 🎯 Expected Behavior

**When everything works:**

1. Organization adds employee
2. System generates random password
3. Email sent immediately
4. Message shown: "Employee added successfully! Login credentials sent to..."
5. Employee receives email within seconds
6. Email contains: Name, Email, Password, Organization
7. Employee can login immediately

**Email format:**
```
Subject: MyRemoteDesk - Login Info

Name: John Doe
Email: john@example.com
Password: xK9mP2qR
Organization: TechCorp

FROM - MyRemoteDesk
```

---

## 💡 Pro Tips

1. **Always test with your own email first**
2. **Check spam folder** - Gmail might flag automated emails
3. **Keep terminal open** to see error messages
4. **Use `fail_silently=False`** to catch all errors
5. **Test `python test_email.py`** before adding employees
6. **Restart Django** after changing email settings

---

**Still having issues? Run `python test_email.py` and share the error message!**

