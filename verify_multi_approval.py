import requests
import json

BASE_URL = "http://127.0.0.1:8001/api"

def login(username, password):
    response = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if response.status_code == 200:
        return response.json()['access']
    else:
        print(f"Login failed for {username}: {response.text}")
        return None

def create_user(token, username, email, role, sub_admin_role=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "username": username,
        "email": email,
        "first_name": username.capitalize(),
        "last_name": "Test",
        "role": role,
        "password": "password123",
        "confirm_password": "password123",
        "account_status": "ACTIVE",
        "is_active": True
    }
    if sub_admin_role:
        data["sub_admin_role"] = sub_admin_role
    
    # Using the detail view to create/update if needed, or just use invite logic
    # For simplicity, let's assume we can create users via a script or they already exist.
    # I'll use the invite endpoint but since it's a test, I'll just manually create them in DB if needed.
    # Actually, I'll try to use the invite endpoint and then manually activate them.
    
    response = requests.post(f"{BASE_URL}/users/invite/", json=data, headers=headers)
    if response.status_code == 201:
        print(f"User {username} invited.")
        return response.json()
    else:
        print(f"Failed to invite {username}: {response.text}")
        return None

def main():
    admin_token = login("admin", "admin")
    if not admin_token: return

    # 1. Ensure we have test users
    # Sub-Admins
    # I'll just use the usernames if they exist, or create them.
    # For this test, I'll assume I can create them.
    
    # 2. Create Project as Contractor
    # I'll use the admin token to create it for now to test the backend logic, 
    # or login as a contractor if I have one.
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get some user IDs
    users_resp = requests.get(f"{BASE_URL}/users/", headers=headers)
    users = users_resp.json()
    
    sub_admins = [u['id'] for u in users if u['role'] == 'SPV_Official'][:2] # Using SPV as sub-admin for test if needed
    # Better: find real sub-admins
    sub_admins = [u['id'] for u in users if u['sub_admin_role']][:2]
    admins = [u['id'] for u in users if u['role'] in ['SPV_Official', 'NICDC_HQ']][:1]

    if not sub_admins or not admins:
        print("Not enough users for test. Please ensure you have at least 2 sub-admins and 1 admin.")
        return

    print(f"Using Sub-Admins: {sub_admins}")
    print(f"Using Admins: {admins}")

    project_data = {
        "name": "Multi-Stage Test Project",
        "description": "Testing multi-stage approval flow",
        "budget": 1000000,
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "authority_type": "DISTRICT",
        "assigned_sub_admins": sub_admins,
        "assigned_admins": admins,
        "division": "Test Division",
        "district": "Test District"
    }

    response = requests.post(f"{BASE_URL}/projects/", json=project_data, headers=headers)
    if response.status_code != 201:
        print(f"Failed to create project: {response.text}")
        return
    
    project = response.json()
    project_id = project['id']
    print(f"Project created with ID: {project_id}, Status: {project['status']}")

    # 3. Verify Approvals
    resp = requests.get(f"{BASE_URL}/projects/{project_id}/", headers=headers)
    project = resp.json()
    print(f"Initial Approvals: {len(project['approvals'])}")
    for app in project['approvals']:
        print(f"  - {app['approver_details']['username']} ({app['stage']}): {app['status']}")

    # 4. Approve as Sub-Admins
    for sub_admin_id in sub_admins:
        # Find username for this ID
        user = next(u for u in users if u['id'] == sub_admin_id)
        # We need token for this user. For test, I'll assume password is 'admin' or similar if they were seeded.
        # If not, I'll just use the admin token if the view allows it (it shouldn't, but for testing I might need to bypass)
        # Actually, I'll just login as them.
        token = login(user['username'], "admin") # Assuming seeded users have 'admin' password
        if not token: 
            print(f"Could not login as {user['username']}")
            continue
        
        h = {"Authorization": f"Bearer {token}"}
        resp = requests.post(f"{BASE_URL}/projects/{project_id}/sub-admin-approve/", json={"notes": "Looks good"}, headers=h)
        if resp.status_code == 200:
            print(f"Approved by sub-admin {user['username']}. New Status: {resp.json()['status']}")
        else:
            print(f"Failed to approve by {user['username']}: {resp.text}")

    # 5. Approve as Admin
    for admin_id in admins:
        user = next(u for u in users if u['id'] == admin_id)
        token = login(user['username'], "admin")
        if not token: continue
        
        h = {"Authorization": f"Bearer {token}"}
        resp = requests.post(f"{BASE_URL}/projects/{project_id}/approve/", json={"notes": "Final approval"}, headers=h)
        if resp.status_code == 200:
            print(f"Approved by admin {user['username']}. New Status: {resp.json()['status']}")
        else:
            print(f"Failed to approve by {user['username']}: {resp.text}")

if __name__ == "__main__":
    main()
