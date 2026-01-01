import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from projects.models import Project, ProjectApproval

User = get_user_model()

def verify():
    contractor = User.objects.filter(role='EPC_Contractor').first()
    sub_admins = list(User.objects.filter(sub_admin_role__isnull=False)[:2])
    admins = list(User.objects.filter(role__in=['SPV_Official', 'NICDC_HQ'])[:1])

    if not contractor or len(sub_admins) < 2 or not admins:
        print("Not enough users for test")
        return

    project = Project.objects.create(
        name='Logic Test Project',
        created_by=contractor,
        authority_type='DISTRICT'
    )
    project.assigned_sub_admins.set(sub_admins)
    project.assigned_admins.set(admins)

    # Simulate perform_create (Contractor only assigns sub-admins)
    for sa in sub_admins:
        ProjectApproval.objects.create(project=project, approver=sa, stage='SUB_ADMIN')
    
    project.status = 'Pending Sub-Admin Approval'
    project.current_approval_stage = 'SUB_ADMIN'
    project.save()
    print(f"Project created: {project.name}, Status: {project.status}")

    # Simulate sub-admin approvals
    for i, sa in enumerate(sub_admins):
        app = ProjectApproval.objects.get(project=project, approver=sa, stage='SUB_ADMIN')
        app.status = 'Approved'
        app.save()
        
        pending = ProjectApproval.objects.filter(project=project, stage='SUB_ADMIN', status='Pending').exists()
        if not pending:
            # Last sub-admin assigns admins
            project.assigned_admins.set(admins)
            for a in admins:
                ProjectApproval.objects.create(project=project, approver=a, stage='ADMIN')
            
            project.status = 'Pending Admin Approval'
            project.current_approval_stage = 'ADMIN'
            project.save()
        print(f"Approved by sub-admin {sa.username}. New Status: {project.status}")

    # Simulate admin approvals
    for a in admins:
        app = ProjectApproval.objects.get(project=project, approver=a, stage='ADMIN')
        app.status = 'Approved'
        app.save()
        
        pending = ProjectApproval.objects.filter(project=project, stage='ADMIN', status='Pending').exists()
        if not pending:
            project.status = 'Planning'
            project.current_approval_stage = 'COMPLETED'
            project.save()
        print(f"Approved by admin {a.username}. New Status: {project.status}")

if __name__ == "__main__":
    verify()
