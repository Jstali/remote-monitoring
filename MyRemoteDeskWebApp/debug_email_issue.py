#!/usr/bin/env python
"""
Complete Email Debug Script
This will test everything and show you exactly what's wrong
"""

print("\n" + "="*70)
print("MYREMOTEDESK - EMAIL DEBUGGING TOOL")
print("="*70 + "\n")

import os
import sys

# Setup Django
print("1. Setting up Django...")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MyRemoteDesk.settings')

try:
    import django
    django.setup()
    print("   ✅ Django setup successful\n")
except Exception as e:
    print(f"   ❌ Django setup failed: {e}\n")
    sys.exit(1)

# Import settings
from django.conf import settings
from django.core.mail import send_mail

print("2. Checking Email Configuration...")
print("-" * 70)
print(f"   Backend:  {settings.EMAIL_BACKEND}")
print(f"   Host:     {settings.EMAIL_HOST}")
print(f"   Port:     {settings.EMAIL_PORT}")
print(f"   TLS:      {settings.EMAIL_USE_TLS}")
print(f"   User:     {settings.EMAIL_HOST_USER}")
print(f"   Password: {'*' * len(settings.EMAIL_HOST_PASSWORD)} ({len(settings.EMAIL_HOST_PASSWORD)} chars)")
print("-" * 70)

# Check password format
if ' ' in settings.EMAIL_HOST_PASSWORD:
    print("   ⚠️  WARNING: Password contains spaces! This will fail!")
    print("   Fix: Remove all spaces from EMAIL_HOST_PASSWORD in settings.py")
else:
    print("   ✅ Password format looks good (no spaces)\n")

# Test connection to SMTP server
print("3. Testing connection to Gmail SMTP server...")
import socket
try:
    sock = socket.create_connection(('smtp.gmail.com', 587), timeout=10)
    sock.close()
    print("   ✅ Can connect to smtp.gmail.com:587\n")
except Exception as e:
    print(f"   ❌ Cannot connect to SMTP server: {e}")
    print("   This might be a firewall/network issue\n")

# Test SMTP authentication
print("4. Testing SMTP Authentication...")
import smtplib
try:
    server = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
    server.starttls()
    server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
    server.quit()
    print("   ✅ SMTP authentication successful!\n")
except smtplib.SMTPAuthenticationError as e:
    print(f"   ❌ Authentication FAILED: {e}")
    print("\n   POSSIBLE FIXES:")
    print("   1. Go to: https://myaccount.google.com/apppasswords")
    print("   2. Delete old app password and generate NEW one")
    print("   3. Copy the new password (remove spaces)")
    print("   4. Update EMAIL_HOST_PASSWORD in settings.py")
    print("   5. Restart Django server\n")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ SMTP Error: {e}\n")
    sys.exit(1)

# Test sending actual email
print("5. Sending test email...")
print(f"   From: {settings.EMAIL_HOST_USER}")
print(f"   To:   {settings.EMAIL_HOST_USER}")
print()

try:
    result = send_mail(
        subject='MyRemoteDesk - Email Test',
        message='✅ SUCCESS! If you receive this email, your configuration is working perfectly!',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[settings.EMAIL_HOST_USER],
        fail_silently=False,
    )
    
    print("="*70)
    print("✅✅✅ SUCCESS! EMAIL SENT SUCCESSFULLY! ✅✅✅")
    print("="*70)
    print(f"\n📧 Email sent to: {settings.EMAIL_HOST_USER}")
    print("\n📋 Next Steps:")
    print("   1. Check your inbox (might take 10-30 seconds)")
    print("   2. Check SPAM folder")
    print("   3. Check Promotions tab (if using Gmail)")
    print("\n   If you receive the email, your configuration is WORKING!")
    print("   Employee emails should now send successfully.")
    print("\n   If employee emails STILL don't send:")
    print("   - Make sure Django server is restarted")
    print("   - Check what error message appears when adding employee")
    print("="*70 + "\n")
    
except smtplib.SMTPRecipientsRefused as e:
    print(f"❌ Recipient email rejected: {e}")
    print("   Check if email address is valid\n")
except smtplib.SMTPSenderRefused as e:
    print(f"❌ Sender email rejected: {e}")
    print("   Your FROM email might be blocked\n")
except Exception as e:
    print("="*70)
    print(f"❌ FAILED TO SEND EMAIL")
    print("="*70)
    print(f"Error Type: {type(e).__name__}")
    print(f"Error: {e}\n")
    print("TROUBLESHOOTING:")
    print("1. Verify app password is correct")
    print("2. Check if 2-Step Verification is enabled")
    print("3. Try generating a NEW app password")
    print("4. Check Gmail security settings")
    print("="*70 + "\n")
    sys.exit(1)

