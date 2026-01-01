import requests

BASE_URL = "http://127.0.0.1:8000/api"

def test_user_list():
    # 1. Login
    print("Logging in...")
    login_data = {
        "username": "admin",
        "password": "admin"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
        if response.status_code != 200:
            print(f"Login failed: {response.status_code}")
            return
        
        tokens = response.json()
        access_token = tokens['access']
        print("Login successful. Token obtained.")
        
        # 2. Fetch User List
        print("Fetching user list...")
        headers = {
            "Authorization": f"Bearer {access_token}"
        }
        response = requests.get(f"{BASE_URL}/users/", headers=headers)
        
        if response.status_code == 200:
            print("User list fetched successfully!")
        else:
            print(f"Failed to fetch user list: {response.status_code}")
            with open("error.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("Error saved to error.html")
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    test_user_list()
