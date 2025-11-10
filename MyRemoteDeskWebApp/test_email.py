#!/usr/bin/env python
"""
Test Email Configuration
Run this to test if email sending works
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MyRemoteDesk.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

print("=" * 60)
print("Testing Email Configuration")
print("=" * 60)
print()

print(f"Email Backend: {settings.EMAIL_BACKEND}")
print(f"Email Host: {settings.EMAIL_HOST}")
print(f"Email Port: {settings.EMAIL_PORT}")
print(f"Email User: {settings.EMAIL_HOST_USER}")
print(f"Email Password: {'*' * len(settings.EMAIL_HOST_PASSWORD)}")
print(f"Use TLS: {settings.EMAIL_USE_TLS}")
print()

print("Sending test email...")
print()

try:
    result = send_mail(
        subject='MyRemoteDesk - Test Email',
        message='This is a test email from MyRemoteDesk. If you receive this, email configuration is working correctly!',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[settings.EMAIL_HOST_USER],  # Send to yourself
        fail_silently=False,
    )
    
    if result == 1:
        print("✅ SUCCESS! Email sent successfully!")
        print(f"   Email sent to: {settings.EMAIL_HOST_USER}")
        print()
        print("Check your inbox (and spam folder)!")
    else:
        print("❌ FAILED! Email was not sent.")
        print(f"   Result code: {result}")
        
except Exception as e:
    print("❌ ERROR! Failed to send email.")
    print(f"   Error type: {type(e).__name__}")
    print(f"   Error message: {str(e)}")
    print()
    print("Common issues:")
    print("  1. Wrong email or app password")
    print("  2. Gmail blocking access (enable 'Less secure app access')")
    print("  3. 2FA not configured properly")
    print("  4. App password not generated correctly")
    print("  5. Network/firewall blocking SMTP port 587")

print()
print("=" * 60)

