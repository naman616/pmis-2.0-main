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

if not spv_admin:
    print("User 'spv_admin' not found. Creating it...")
    spv_admin = User.objects.create_superuser('spv_admin', 'admin@example.com', 'password123')
    spv_admin.role = 'SPV_Official'
    spv_admin.save()

print(f"Target User: {spv_admin.username} (ID: {spv_admin.id})")

# Find a project to assign
project = Project.objects.filter(status__icontains='Pending').first()

if not project:
    print("No pending projects found. Creating one...")
    project = Project.objects.create(
        name="Fix Test Project",
        description="Created to test approvals",
        status="Pending Sub-Admin Approval",
        current_approval_stage="SUB_ADMIN",
        created_by=spv_admin
    )

print(f"Target Project: {project.name} (ID: {project.id})")
print(f"Current Stage: {project.current_approval_stage}")

# Assign spv_admin as approver for the CURRENT stage
stage = project.current_approval_stage

if stage == 'SUB_ADMIN':
    project.assigned_sub_admins.add(spv_admin)
    print(f"Added {spv_admin.username} to assigned_sub_admins")
elif stage == 'ADMIN':
    project.assigned_admins.add(spv_admin)
    print(f"Added {spv_admin.username} to assigned_admins")

# Create/Update ProjectApproval
approval, created = ProjectApproval.objects.get_or_create(
    project=project,
    approver=spv_admin,
    stage=stage,
    defaults={'status': 'Pending'}
)

if not created:
    approval.status = 'Pending'
    approval.save()
    print("Updated existing approval to Pending")
else:
    print("Created new approval record")

print("\nSUCCESS! You should now see this project in the Approvals tab when logged in as 'spv_admin'.")
