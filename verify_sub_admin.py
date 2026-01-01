import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_sub_admin_invite():
    # 1. Login as Admin
    print("Logging in...")
    login_data = {
        "username": "admin",
        "password": "admin"
    }
    response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
    if response.status_code != 200:
        print(f"Login failed: {response.status_code}")
        return
    
    tokens = response.json()
    access_token = tokens['access']
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # 2. Invite User with Sub Admin Role
    print("Inviting user with DISTRICT role...")
    invite_data = {
        "email": "district.officer@example.com",
        "first_name": "District",
        "last_name": "Officer",
        "role": "PMNC_Team",
        "sub_admin_role": "DISTRICT"
    }
    
    response = requests.post(f"{BASE_URL}/users/invite/", json=invite_data, headers=headers)
    if response.status_code == 201:
        print("Invite sent successfully!")
        user_id = response.json().get('user_id')
        print(f"User ID: {user_id}")
        
        # 3. Verify User Details
        print("Fetching user details...")
        response = requests.get(f"{BASE_URL}/users/{user_id}/", headers=headers)
        if response.status_code == 200:
            user_data = response.json()
            print(f"User Role: {user_data.get('role')}")
            print(f"Sub Admin Role: {user_data.get('sub_admin_role')}")
            
            if user_data.get('sub_admin_role') == 'DISTRICT':
                print("SUCCESS: Sub Admin Role verified!")
            else:
                print(f"FAILURE: Expected DISTRICT, got {user_data.get('sub_admin_role')}")
        else:
            print(f"Failed to fetch user details: {response.status_code}")
            
    elif response.status_code == 400 and "already exists" in response.text:
         print("User already exists. Skipping creation.")
         # Try to find the user and check role
         response = requests.get(f"{BASE_URL}/users/?search=district.officer", headers=headers)
         if response.status_code == 200:
             results = response.json()
             if results:
                 user = results[0]
                 print(f"Found existing user. Sub Admin Role: {user.get('sub_admin_role')}")
    else:
        print(f"Invite failed: {response.status_code} {response.text}")

if __name__ == "__main__":
    test_sub_admin_invite()
