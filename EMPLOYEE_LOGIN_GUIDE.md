# 👨‍💻 Employee Login Process - Complete Guide

## 🔑 Overview

Employees log in through the web portal using credentials provided by their organization. Let me explain the complete flow step-by-step.

---

## 📋 How Employee Gets Login Credentials

### **Step 1: Organization Creates Employee Account**

```
1. Organization logs into their dashboard
2. Goes to: "Create Employee" section
3. Fills employee form:
   ├─ Employee Name: "John Doe"
   ├─ Employee Email: "john@example.com"
   ├─ Department: "IT"
   ├─ Designation: "Software Developer"
   └─ Contact: "+1234567890"

4. Clicks "Add Employee" button
```

**What Happens Behind the Scenes:**
```python
# In views.py - add_emp function (line ~393)

def add_emp(request):
    # Get form data
    e_name = request.POST['e_name']
    e_email = request.POST['e_email']
    
    # Generate random password automatically
    e_password = pwo.generate()  # e.g., "xK9mP2qR"
    
    # Create employee record in database
    empObj = Employee.objects.create(
        e_name=e_name,
        e_email=e_email,
        e_password=e_password,  # Stored in database
        o_id=current_organization
    )
    
    # Send email with login credentials
    subject = 'MyRemoteDesk - Login Info'
    message = f'''
    Name: {e_name}
    Email: {e_email}
    Password: {e_password}
    
    Please login at: http://localhost:8000/LoginUser
    '''
    send_mail(subject, message, settings.EMAIL_HOST_USER, [e_email])
```

**Email Employee Receives:**
```
To: john@example.com
Subject: MyRemoteDesk - Login Info

Name: John Doe
Email: john@example.com
Password: xK9mP2qR
Organization: TechCorp

Please login at: http://localhost:8000/LoginUser

FROM - MyRemoteDesk
```

---

## 🚀 Employee Login Process

### **Step 2: Employee Visits Login Page**

**URL:** http://localhost:8000/LoginUser

**What They See:**
```
┌──────────────────────────────────────┐
│      MyRemoteDesk - Employee Login   │
├──────────────────────────────────────┤
│                                      │
│  Email Address:                      │
│  [________________________]          │
│                                      │
│  Password:                           │
│  [________________________]          │
│                                      │
│  [Login Button]                      │
│                                      │
│  Forgot Password?                    │
└──────────────────────────────────────┘
```

---

### **Step 3: Employee Enters Credentials**

```
Employee fills form:
├─ Email: john@example.com
└─ Password: xK9mP2qR (from email)

Clicks "Login" button
```

---

### **Step 4: System Validates Credentials**

**Code Execution Flow:**

```python
# In views.py - user_login function (line 113-129)

def user_login(request):
    if request.method == "POST":
        # 1. Get entered credentials
        e_email = request.POST['e_email']      # "john@example.com"
        e_pass = request.POST['e_pass']        # "xK9mP2qR"
        
        # 2. Search database for matching employee
        user_details = Employee.objects.filter(
            e_email=e_email, 
            e_password=e_pass
        ).values()
        
        # 3. Check if employee exists with these credentials
        if user_details:
            # ✅ SUCCESS - Credentials matched!
            
            # 4. Create session (logs user in)
            request.session['logged_in'] = True
            request.session['u_email'] = user_details[0]["e_email"]
            request.session['u_id'] = user_details[0]["id"]
            request.session['u_name'] = user_details[0]["e_name"]
            request.session['u_oid'] = user_details[0]["o_id_id"]  # Organization ID
            request.session['u_type'] = "emp"  # Mark as employee
            
            # 5. Redirect to employee dashboard
            return HttpResponseRedirect('/user_index')
        else:
            # ❌ FAILED - Wrong credentials
            return render(request, 'EmpLogin.html', {'msg': "0"})
    else:
        # Show login page
        return render(request, 'EmpLogin.html')
```

---

## 🔍 Step-by-Step Breakdown

### **What Happens When Employee Clicks "Login":**

```
┌────────────────────────────────────────────────────────┐
│ Step 1: Browser sends form data to server             │
│                                                        │
│ POST http://localhost:8000/LoginUser                  │
│ Data: {                                               │
│   e_email: "john@example.com",                        │
│   e_pass: "xK9mP2qR"                                  │
│ }                                                      │
└───────────────────┬────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────────┐
│ Step 2: Django receives request                       │
│                                                        │
│ Routes to: app.views.user_login()                     │
└───────────────────┬────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────────┐
│ Step 3: Query PostgreSQL database                     │
│                                                        │
│ SELECT * FROM app_employee                            │
│ WHERE e_email = 'john@example.com'                    │
│   AND e_password = 'xK9mP2qR';                        │
│                                                        │
│ Result: Found employee ID 5                           │
└───────────────────┬────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────────┐
│ Step 4: Create session (login successful)             │
│                                                        │
│ Session data stored:                                  │
│ - logged_in: True                                     │
│ - u_email: "john@example.com"                         │
│ - u_id: 5                                             │
│ - u_name: "John Doe"                                  │
│ - u_oid: 1 (organization ID)                          │
│ - u_type: "emp" (employee type)                       │
└───────────────────┬────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────────┐
│ Step 5: Redirect to employee dashboard                │
│                                                        │
│ URL: http://localhost:8000/user_index                 │
│ Employee is now logged in!                            │
└────────────────────────────────────────────────────────┘
```

---

## 📊 Database Query Example

**When employee logs in, this happens in PostgreSQL:**

```sql
-- Database table: app_employee
┌────┬───────────┬──────────────────────┬────────────┬──────┬──────────┐
│ id │  e_name   │      e_email         │ e_password │ o_id │ e_contact│
├────┼───────────┼──────────────────────┼────────────┼──────┼──────────┤
│ 1  │ John Doe  │ john@example.com     │ xK9mP2qR   │  1   │ +123456  │
│ 2  │ Jane Smith│ jane@example.com     │ aB5cD8eF   │  1   │ +789012  │
│ 3  │ Bob Wilson│ bob@example.com      │ pQ3rS7tU   │  1   │ +345678  │
└────┴───────────┴──────────────────────┴────────────┴──────┴──────────┘

-- Login attempt:
-- Email: john@example.com
-- Password: xK9mP2qR

Query executed:
SELECT * FROM app_employee 
WHERE e_email = 'john@example.com' 
  AND e_password = 'xK9mP2qR';

Result:
✅ Match found! (Row ID 1)
   → Login successful
   → Create session
   → Redirect to dashboard

If no match:
❌ No results
   → Login failed
   → Show error message
```

---

## 🔐 Session Management

### **What is a Session?**

A session is like a "login ticket" that proves the employee is logged in.

```python
# After successful login, session is created:
request.session = {
    'logged_in': True,              # Yes, user is logged in
    'u_email': 'john@example.com',  # Employee's email
    'u_id': 5,                      # Employee's database ID
    'u_name': 'John Doe',           # Employee's name
    'u_oid': 1,                     # Their organization ID
    'u_type': 'emp'                 # Type: employee (not organization)
}

# This session is stored on the server
# A cookie is sent to the browser to remember it
```

**How Session Works:**

```
Login → Session Created → Cookie Sent to Browser

Every subsequent request:
Browser → Sends cookie → Server checks session → Grants access

When employee visits any protected page:
1. Check if session exists
2. Check if u_type == "emp"
3. If yes → Show page
4. If no → Redirect to login
```

---

## 🛡️ Protected Pages (Login Required)

### **Employee-Only Pages Protection:**

```python
# Decorator function (line 58-69)
@user_login_required
def user_index(request):
    return render(request, 'EmpIndex.html')

# Before showing employee dashboard:
1. Check: Is 'logged_in' in session?
   └─ No → Redirect to /LoginUser
   
2. Check: Is u_type == 'emp'?
   └─ No → Show error, redirect to home
   
3. Both checks passed → Show dashboard
```

**Example:**

```python
# Employee tries to access: http://localhost:8000/user_index

def user_login_required(function):
    def wrapper(request, *args, **kw):
        if 'logged_in' in request.session:
            if request.session['u_type'] == 'emp':
                # ✅ Logged in as employee
                return function(request, *args, **kw)
            else:
                # ❌ Logged in but not as employee (maybe as org)
                messages.error(request, "You don't have privilege!")
                return HttpResponseRedirect('/')
        else:
            # ❌ Not logged in at all
            messages.error(request, "Please login!")
            return HttpResponseRedirect('/LoginUser')
    return wrapper
```

---

## 🔄 Complete Employee Login Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                  EMPLOYEE LOGIN FLOW                        │
└─────────────────────────────────────────────────────────────┘

1. ORGANIZATION CREATES EMPLOYEE
   ┌──────────────────────┐
   │ Org adds new employee│
   └──────────┬───────────┘
              ↓
   ┌──────────────────────┐
   │ System generates     │
   │ random password      │
   │ (e.g., xK9mP2qR)     │
   └──────────┬───────────┘
              ↓
   ┌──────────────────────┐
   │ Saves to database    │
   └──────────┬───────────┘
              ↓
   ┌──────────────────────┐
   │ Sends email to       │
   │ employee with        │
   │ login credentials    │
   └──────────────────────┘

2. EMPLOYEE RECEIVES EMAIL
   ┌──────────────────────┐
   │ Email: john@ex.com   │
   │ Pass: xK9mP2qR       │
   │ Link: /LoginUser     │
   └──────────┬───────────┘
              ↓

3. EMPLOYEE OPENS LOGIN PAGE
   ┌──────────────────────┐
   │ http://localhost:    │
   │ 8000/LoginUser       │
   └──────────┬───────────┘
              ↓

4. EMPLOYEE ENTERS CREDENTIALS
   ┌──────────────────────┐
   │ Email: john@ex.com   │
   │ Pass: xK9mP2qR       │
   └──────────┬───────────┘
              ↓

5. SYSTEM VALIDATES
   ┌──────────────────────┐
   │ Query database       │
   │ Check if match       │
   └──────────┬───────────┘
              ↓
        ┌─────┴─────┐
        │           │
    ✅ Match    ❌ No Match
        │           │
        ↓           ↓
   Create        Show Error
   Session       "Wrong credentials"
        │
        ↓
   Redirect to
   Dashboard

6. EMPLOYEE DASHBOARD
   ┌──────────────────────┐
   │ Welcome, John Doe!   │
   │                      │
   │ • My Tasks           │
   │ • My Projects        │
   │ • My Attendance      │
   │ • Notices            │
   └──────────────────────┘
```

---

## 🎯 Employee vs Organization Login

### **Key Differences:**

| Aspect | Employee Login | Organization Login |
|--------|---------------|-------------------|
| **URL** | `/LoginUser` | `/LoginOrg` |
| **Credentials** | Given by organization | Self-registered |
| **Session Type** | `u_type = "emp"` | `u_type = "org"` |
| **Dashboard** | `/user_index` | `/org_index` |
| **Permissions** | View own data only | View all employees |
| **Can Access** | Own tasks, attendance | All employees, create projects |

**Session Comparison:**

```python
# Employee session:
{
    'u_type': 'emp',
    'u_id': 5,
    'u_name': 'John Doe',
    'u_oid': 1  # Which org they belong to
}

# Organization session:
{
    'u_type': 'org',
    'o_id': 1,
    'o_name': 'TechCorp',
    'o_email': 'admin@techcorp.com'
}
```

---

## 🔧 Desktop App Login

**Desktop app login is SEPARATE:**

```
1. Employee opens desktop app (Electron)
2. Sees login screen
3. Enters SAME credentials (email + password)
4. Desktop app:
   ├─ Validates with web server
   ├─ Stores credentials locally
   ├─ Starts monitoring in background
   └─ Sends data to server with employee ID
```

**Desktop app validates against the SAME database:**

```javascript
// Desktop app login.js

// Sends credentials to Django
fetch('http://localhost:8000/api/validate-employee', {
    method: 'POST',
    body: JSON.stringify({
        email: entered_email,
        password: entered_password
    })
})
.then(response => {
    if (response.ok) {
        // Login successful
        startMonitoring();
    }
})
```

---

## 📝 Employee Login URLs

**Main URLs:**

```
Login Page:          http://localhost:8000/LoginUser
Employee Dashboard:  http://localhost:8000/user_index
Forgot Password:     http://localhost:8000/user-forgot-password
Change Password:     http://localhost:8000/user_change_password
Logout:             http://localhost:8000/logout
```

---

## 🚨 Common Issues

### **Issue 1: "Wrong Credentials" Error**

**Possible causes:**
- ❌ Wrong email or password
- ❌ Employee not yet created by organization
- ❌ Typo in credentials
- ❌ Copy-paste added extra spaces

**Solution:**
```
1. Double-check email (exact match)
2. Check password (case-sensitive!)
3. Try "Forgot Password" feature
4. Contact organization to resend credentials
```

### **Issue 2: "Please Login" Message**

**Cause:** Session expired or not logged in

**Solution:**
```
1. Go to /LoginUser
2. Enter credentials again
3. Session will be recreated
```

### **Issue 3: Can't Access Organization Pages**

**Cause:** Logged in as employee, trying to access org pages

**Solution:**
```
Employees can only access employee pages:
✅ /user_index
✅ /emp-view-tasks
✅ /user-view-attendance

Cannot access:
❌ /org_index (organization only)
❌ /create-emp (organization only)
```

---

## 🔑 Password Management

### **Change Password:**

```
1. Employee logs in
2. Goes to: Change Password
3. Enters:
   - Old password
   - New password
   - Confirm new password
4. System updates database
5. Email notification sent
```

### **Forgot Password:**

```
1. Click "Forgot Password" on login page
2. Enter email address
3. Receive OTP via email
4. Enter OTP to verify
5. Set new password
6. Login with new password
```

---

## ✅ Summary

**Employee Login Process:**

1. ✅ Organization creates employee account
2. ✅ Employee receives email with credentials
3. ✅ Employee visits `/LoginUser`
4. ✅ Enters email and password
5. ✅ System checks database
6. ✅ If match found → Create session
7. ✅ Redirect to employee dashboard
8. ✅ Employee can now access their portal

**Key Points:**
- 🔐 Credentials are provided by organization
- 📧 Sent via email automatically
- 🔑 Password can be changed later
- 🚪 Session-based (stays logged in)
- 🛡️ Only employee pages accessible
- 📱 Same credentials for desktop app

---

**Need more details about any specific part? Just ask!** 🚀

