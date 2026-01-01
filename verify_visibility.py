import os
import django
import sys

# Set up Django environment
sys.path.append(os.path.join(os.getcwd(), 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from projects.models import Project
from rest_framework.test import APIRequestFactory, force_authenticate
from projects.views import ProjectViewSet

User = get_user_model()

def verify_visibility():
    print("Starting Visibility Verification...")
    
    # 1. Get or create users
    admin, _ = User.objects.get_or_create(
        username='test_admin',
        defaults={'email': 'admin@test.com', 'role': 'SPV_Official'}
    )
    if _: admin.set_password('password123'); admin.save()
    
    contractor, _ = User.objects.get_or_create(
        username='test_contractor',
        defaults={'email': 'contractor@test.com', 'role': 'EPC_Contractor'}
    )
    if _: contractor.set_password('password123'); contractor.save()
    
    # 2. Clear old test projects
    Project.objects.filter(name__startswith="Test Project").delete()
    
    # 3. Create projects
    admin_project = Project.objects.create(
        name="Test Project Admin",
        created_by=admin,
        status='Planning'
    )
    contractor_project = Project.objects.create(
        name="Test Project Contractor",
        created_by=contractor,
        status='Planning'
    )
    
    print(f"Created Admin Project: {admin_project.id}")
    print(f"Created Contractor Project: {contractor_project.id}")
    
    factory = APIRequestFactory()
    view = ProjectViewSet.as_view({'get': 'list'})
    
    # 4. Test Contractor Visibility
    request = factory.get('/api/projects/')
    force_authenticate(request, user=contractor)
    response = view(request)
    
    contractor_visible_ids = [p['id'] for p in response.data]
    print(f"Contractor sees project IDs: {contractor_visible_ids}")
    
    assert contractor_project.id in contractor_visible_ids, "Contractor should see their own project"
    assert admin_project.id not in contractor_visible_ids, "Contractor should NOT see admin's project"
    
    # 5. Test Admin Visibility
    request = factory.get('/api/projects/')
    force_authenticate(request, user=admin)
    response = view(request)
    
    admin_visible_ids = [p['id'] for p in response.data]
    print(f"Admin sees project IDs: {admin_visible_ids}")
    
    assert admin_project.id in admin_visible_ids, "Admin should see their own project"
    assert contractor_project.id in admin_visible_ids, "Admin should see contractor's project"
    
    print("\nSUCCESS: Project visibility is correctly enforced!")

if __name__ == "__main__":
    try:
        verify_visibility()
    except Exception as e:
        print(f"\nFAILURE: {e}")
        sys.exit(1)
