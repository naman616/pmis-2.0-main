import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_approvals_page():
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
    
    # 2. Create Pending Project
    print("Creating Pending Project...")
    project_data = {
        "name": "Pending Project 1",
        "description": "Should appear in Approvals",
        "start_date": "2024-01-01", 
        "end_date": "2024-12-31",
        "budget": 500000,
        "status": "Pending Admin Approval"
    }
    
    response = requests.post(f"{BASE_URL}/projects/", json=project_data, headers=admin_headers)
    if response.status_code != 201:
        print(f"Project creation failed: {response.status_code}")
        return
    
    project_id = response.json()['id']
    print(f"Project Created: ID {project_id}")
    
    # 3. Verify Project Status
    print("Verifying Project Status...")
    response = requests.get(f"{BASE_URL}/projects/{project_id}/", headers=admin_headers)
    project = response.json()
    print(f"Status: {project['status']}")
    
    if project['status'] == 'Pending Admin Approval':
        print("SUCCESS: Project is pending.")
    else:
        print("FAILURE: Project is not pending.")

    # Note: We can't easily verify frontend routing via python script, 
    # but we verified the backend data is correct for the frontend to consume.
    # The frontend logic in Approvals.jsx filters for this status.

if __name__ == "__main__":
    test_approvals_page()
