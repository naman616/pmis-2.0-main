import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import Project, ProjectApproval

pending_projects = Project.objects.filter(status__icontains='Pending')
print(f"Found {pending_projects.count()} pending projects.")

for p in pending_projects:
    print(f"Project: {p.name} (ID: {p.id})")
    print(f"  Status: {p.status}")
    print(f"  Current Stage: {p.current_approval_stage}")
    print(f"  Approvals:")
    for a in p.approvals.all():
        print(f"    Approver: {a.approver.username} (ID: {a.approver.id}), Stage: {a.stage}, Status: {a.status}")
    print("-" * 20)
