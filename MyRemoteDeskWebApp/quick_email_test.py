#!/usr/bin/env python
"""Quick Email Test - Run this to test if email works"""

print("Starting email test...")
print()

# Test 1: Check if we can import Django
try:
    import django
    print("✓ Django imported successfully")
except ImportError as e:
    print("✗ Cannot import Django:", e)
    exit(1)

# Test 2: Setup Django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MyRemoteDesk.settings')
django.setup()
print("✓ Django setup complete")

# Test 3: Check settings
from django.conf import settings
print("\n" + "="*60)
print("EMAIL SETTINGS:")
print("="*60)
print(f"Backend: {settings.EMAIL_BACKEND}")
print(f"Host: {settings.EMAIL_HOST}")
print(f"Port: {settings.EMAIL_PORT}")
print(f"Use TLS: {settings.EMAIL_USE_TLS}")
print(f"User: {settings.EMAIL_HOST_USER}")
print(f"Password: {'*' * len(settings.EMAIL_HOST_PASSWORD)} ({len(settings.EMAIL_HOST_PASSWORD)} chars)")
print("="*60)
print()

# Test 4: Try sending email
print("Attempting to send test email...")
print(f"To: {settings.EMAIL_HOST_USER}")
print()

from django.core.mail import send_mail

try:
    result = send_mail(
        subject='MyRemoteDesk - Test Email',
        message='This is a test email. If you receive this, email configuration is working!',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[settings.EMAIL_HOST_USER],
        fail_silently=False,
    )
    
    print("="*60)
    print("✅ SUCCESS! EMAIL SENT!")
    print("="*60)
    print(f"Result: {result} email(s) sent")
    print(f"Check inbox of: {settings.EMAIL_HOST_USER}")
    print("(Also check SPAM folder)")
    print()
    
except Exception as e:
    print("="*60)
    print("❌ FAILED! EMAIL NOT SENT")
    print("="*60)
    print(f"Error Type: {type(e).__name__}")
    print(f"Error Message: {str(e)}")
    print()
    print("COMMON FIXES:")
    print("1. Check if app password is correct (no spaces)")
    print("2. Enable 2-Step Verification in Gmail")
    print("3. Generate new app password: https://myaccount.google.com/apppasswords")
    print("4. Make sure no firewall blocking port 587")
    print()

