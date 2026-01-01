import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_approval_workflow():
    # 1. Login as Admin
    print("Logging in as Admin...")
    login_data = {
        "username": "admin",
        "password": "admin"
    }
    response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
    if response.status_code != 200:
        print(f"Login failed: {response.status_code}")
        return
    
    admin_token = response.json()['access']
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # 2. Get Sub-Admin User
    print("Fetching Sub-Admin...")
    response = requests.get(f"{BASE_URL}/users/?search=district.officer", headers=admin_headers)
    if response.status_code != 200 or not response.json():
        print("Sub-Admin not found. Run verify_sub_admin.py first.")
        return
    
    sub_admin = response.json()[0]
    sub_admin_id = sub_admin['id']
    print(f"Found Sub-Admin: {sub_admin['username']} (ID: {sub_admin_id})")
    print(f"Role: {sub_admin.get('role')}")
    print(f"Sub-Admin Role: {sub_admin.get('sub_admin_role')}")
    
    if not sub_admin.get('sub_admin_role'):
        print("Sub-Admin role missing! Attempting to fix...")
        patch_data = {"sub_admin_role": "DISTRICT"}
        response = requests.patch(f"{BASE_URL}/users/{sub_admin_id}/", json=patch_data, headers=admin_headers)
        if response.status_code == 200:
             print("Fixed Sub-Admin role.")
        else:
             print(f"Failed to fix role: {response.status_code} {response.text}")

    # 3. Create Project (as Admin for simplicity, or create another user)
    print("Creating Project...")
    project_data = {
        "name": "Approval Test Project",
        "description": "Testing approval workflow",
        "start_date": "2025-01-01", # Future date? No, let's use today or past to trigger pending
        "end_date": "2025-12-31",
        "budget": 1000000,
        "status": "Pending Admin Approval" # Frontend sets this
    }
    
    response = requests.post(f"{BASE_URL}/projects/", json=project_data, headers=admin_headers)
    if response.status_code != 201:
        print(f"Project creation failed: {response.status_code} {response.text}")
        return
    
    project_id = response.json()['id']
    print(f"Project Created: ID {project_id}")
    
    # 4. Admin Approve & Assign
    print("Admin Approving...")
    approve_data = {
        "sub_admin_id": sub_admin_id,
        "notes": "Approved by Admin"
    }
    response = requests.post(f"{BASE_URL}/projects/{project_id}/approve/", json=approve_data, headers=admin_headers)
    if response.status_code == 200:
        print("Admin Approved Successfully!")
        project = response.json()
        print(f"Status: {project['status']}")
        print(f"Assigned To: {project['assigned_sub_admin']}")
    else:
        print(f"Admin Approval Failed: {response.status_code} {response.text}")
        return

    # 5. Login as Sub-Admin
    # We need password for sub-admin. verify_sub_admin.py didn't set password? 
    # It used invite endpoint which sends email. We can't login easily without setting password.
    # So we will cheat and use Admin to set password or just assume it works if Admin step worked.
    # Actually, we can use the 'admin' user to verify the state change.
    # But to test sub-admin approval, we need to login as sub-admin.
    # Let's reset sub-admin password using a script or just skip this step if too complex.
    # Wait, I can update the sub-admin user using admin credentials to set a password.
    
    print("Setting Sub-Admin password...")
    patch_data = {"password": "password123"}
    response = requests.patch(f"{BASE_URL}/users/{sub_admin_id}/", json=patch_data, headers=admin_headers)
    
    print("Logging in as Sub-Admin...")
    sub_admin_login = {
        "username": sub_admin['username'],
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/auth/login/", json=sub_admin_login)
    if response.status_code != 200:
        print(f"Sub-Admin Login Failed: {response.status_code}")
        return
        
    sub_admin_token = response.json()['access']
    sub_admin_headers = {"Authorization": f"Bearer {sub_admin_token}"}
    
    # 6. Sub-Admin Approve
    print("Sub-Admin Approving...")
    response = requests.post(f"{BASE_URL}/projects/{project_id}/sub-admin-approve/", json={"notes": "Looks good"}, headers=sub_admin_headers)
    if response.status_code == 200:
        print("Sub-Admin Approved Successfully!")
        project = response.json()
        print(f"Status: {project['status']}")
        print(f"Sub-Admin Status: {project['sub_admin_status']}")
        
        if project['status'] == 'In Progress':
            print("SUCCESS: Workflow Verified!")
        else:
            print("FAILURE: Status not updated correctly.")
    else:
        print(f"Sub-Admin Approval Failed: {response.status_code} {response.text}")

if __name__ == "__main__":
    test_approval_workflow()
