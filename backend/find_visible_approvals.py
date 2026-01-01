import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectApproval

print("Searching for visible approvals...")
found = False
for approval in ProjectApproval.objects.filter(status='Pending'):
    if approval.stage == approval.project.current_approval_stage:
        print(f"FOUND VISIBLE APPROVAL:")
        print(f"  User: {approval.approver.username}")
        print(f"  Password: (unknown, likely 'password123' or similar)")
        print(f"  Project: {approval.project.name}")
        found = True

if not found:
    print("No visible approvals found for ANY user.")
