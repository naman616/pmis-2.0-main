import os
import django
import sys

# Add the backend directory to sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectApproval
from django.contrib.auth import get_user_model

User = get_user_model()

print("\n--- PENDING APPROVALS ANALYSIS ---")

pending_approvals = ProjectApproval.objects.filter(status='Pending')
print(f"Total Pending Approvals: {pending_approvals.count()}")

if pending_approvals.count() == 0:
    print("No pending approvals found in the system.")
else:
    for approval in pending_approvals:
        project = approval.project
        approver = approval.approver
        
        print(f"\nProject: {project.name} (ID: {project.id})")
        print(f"  Current Stage: {project.current_approval_stage}")
        print(f"  Approval Stage: {approval.stage}")
        print(f"  Assigned Approver: {approver.username} (ID: {approver.id}, Role: {approver.role})")
        
        # Check if this approval is 'active' (i.e., matches the current stage)
        is_active = (project.current_approval_stage == approval.stage)
        print(f"  Is Active (Visible in Tab): {is_active}")
        
        if not is_active:
            print(f"  [!] This approval is waiting for the project to reach stage '{approval.stage}'")

print("\n----------------------------------")
