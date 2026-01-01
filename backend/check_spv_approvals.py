import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectApproval
from django.contrib.auth import get_user_model

User = get_user_model()
spv_admin = User.objects.filter(username='spv_admin').first()

if spv_admin:
    print(f"Checking approvals for user: {spv_admin.username} (ID: {spv_admin.id})")
    approvals = ProjectApproval.objects.filter(approver=spv_admin, status='Pending')
    print(f"Pending Approvals: {approvals.count()}")
    for a in approvals:
        print(f"  Project: {a.project.name}, Stage: {a.stage}, Current Project Stage: {a.project.current_approval_stage}")
        if a.stage == a.project.current_approval_stage:
            print("    -> SHOULD BE VISIBLE")
        else:
            print("    -> NOT VISIBLE (Stage mismatch)")
else:
    print("User 'spv_admin' not found.")
