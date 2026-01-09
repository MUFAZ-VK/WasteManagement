
from django.core.mail import send_mail
from django.conf import settings
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'WasteManagement.settings')
django.setup()

def test_email():
    try:
        send_mail(
            'Test Email from Smart Waste Tracker',
            'This is a test email to verify email configuration is working.',
            settings.DEFAULT_FROM_EMAIL,
            ['mufazminidjando@gmail.com'],  # Replace with your test email
            fail_silently=False,
        )
        print("Email sent successfully!")
    except Exception as e:
        print(f"Email sending failed: {e}")

if __name__ == "__main__":
    test_email()
