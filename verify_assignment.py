import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_sub_admin_assignment():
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
    
    # 2. Verify Filtering
    print("Verifying Filtering...")
    types = ['DISTRICT', 'DIVISION', 'DEPARTMENT']
    for t in types:
        response = requests.get(f"{BASE_URL}/users/?sub_admin_role={t}", headers=admin_headers)
        if response.status_code == 200:
            users = response.json()
            print(f"Found {len(users)} users for {t}")
            for u in users:
                if u.get('sub_admin_role') != t:
                    print(f"ERROR: User {u['username']} has wrong role {u.get('sub_admin_role')}")
        else:
            print(f"Failed to fetch {t}: {response.status_code}")

    # 3. Create Pending Project
    print("Creating Pending Project...")
    project_data = {
        "name": "Assignment Test Project",
        "description": "Testing assignment",
        "start_date": "2024-01-01", 
        "end_date": "2024-12-31",
        "budget": 500000,
        "status": "Pending Admin Approval"
    }
    
    response = requests.post(f"{BASE_URL}/projects/", json=project_data, headers=admin_headers)
    project_id = response.json()['id']
    print(f"Project Created: ID {project_id}")
    
    # 4. Assign to District Officer (assuming one exists)
    # We know 'district.officer' exists from previous tests
    response = requests.get(f"{BASE_URL}/users/?sub_admin_role=DISTRICT", headers=admin_headers)
    district_users = response.json()
    
    if district_users:
        sub_admin_id = district_users[0]['id']
        print(f"Assigning to {district_users[0]['username']} (ID: {sub_admin_id})")
        
        approve_data = {
            "sub_admin_id": sub_admin_id,
            "notes": "Assigned to District"
        }
        response = requests.post(f"{BASE_URL}/projects/{project_id}/approve/", json=approve_data, headers=admin_headers)
        
        if response.status_code == 200:
            print("Assignment Successful!")
            project = response.json()
            if project['assigned_sub_admin'] == sub_admin_id:
                print("SUCCESS: Project assigned correctly.")
            else:
                print("FAILURE: Project assigned to wrong user.")
        else:
            print(f"Assignment Failed: {response.status_code} {response.text}")
    else:
        print("No District users found to assign.")

if __name__ == "__main__":
    test_sub_admin_assignment()
