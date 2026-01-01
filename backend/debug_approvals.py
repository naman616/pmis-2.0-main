import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectApproval
from django.contrib.auth import get_user_model

User = get_user_model()

print("--- Users ---")
for user in User.objects.all():
    print(f"ID: {user.id}, Username: {user.username}, Role: {user.role}")

print("\n--- Projects ---")
for project in Project.objects.all():
    print(f"ID: {project.id}, Name: {project.name}, Status: {project.status}, Stage: {project.current_approval_stage}")
    print("  Approvals:")
    for approval in project.approvals.all():
        print(f"    Approver: {approval.approver.username}, Stage: {approval.stage}, Status: {approval.status}")
    print("-" * 20)
