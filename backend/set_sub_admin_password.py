import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def set_password():
    try:
        user = User.objects.get(username='district.officer')
        user.set_password('password123')
        user.is_active = True
        user.account_status = 'Active'
        user.save()
        print(f"Password set and account activated for {user.username}")
    except User.DoesNotExist:
        print("User district.officer not found")

if __name__ == "__main__":
    set_password()
