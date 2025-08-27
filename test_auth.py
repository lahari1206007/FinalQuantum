#!/usr/bin/env python3
"""
Test script for authentication system
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_auth_system():
    print("🔐 Testing Authentication System")
    print("=" * 50)
    
    # Test registration
    print("1. Testing user registration...")
    register_data = {
        "username": "testuser2",
        "email": "test2@example.com",
        "password": "password123"
    }
    
    response = requests.post(f"{BASE_URL}/api/register", json=register_data)
    print(f"   Registration status: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    if response.status_code == 200:
        print("   ✅ Registration successful")
    else:
        print("   ❌ Registration failed")
        return
    
    # Test login
    print("\n2. Testing user login...")
    login_data = {
        "username": "testuser2",
        "password": "password123"
    }
    
    response = requests.post(f"{BASE_URL}/api/login", json=login_data)
    print(f"   Login status: {response.status_code}")
    
    if response.status_code == 200:
        login_response = response.json()
        print("   ✅ Login successful")
        
        # Extract token
        token = login_response['data']['token']
        print(f"   Token received: {token[:50]}...")
        
        # Test profile endpoint
        print("\n3. Testing profile endpoint...")
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/api/profile", headers=headers)
        print(f"   Profile status: {response.status_code}")
        
        if response.status_code == 200:
            profile_data = response.json()
            print("   ✅ Profile retrieved successfully")
            print(f"   User: {profile_data['data']['username']}")
            print(f"   Email: {profile_data['data']['email']}")
            print(f"   Role: {profile_data['data']['role']}")
        else:
            print("   ❌ Profile retrieval failed")
        
        # Test activity endpoint
        print("\n4. Testing activity endpoint...")
        response = requests.get(f"{BASE_URL}/api/activity", headers=headers)
        print(f"   Activity status: {response.status_code}")
        
        if response.status_code == 200:
            activity_data = response.json()
            print("   ✅ Activity retrieved successfully")
            print(f"   Activities found: {len(activity_data['data']['activities'])}")
        else:
            print("   ❌ Activity retrieval failed")
        
        # Test protected endpoint without token
        print("\n5. Testing protected endpoint without token...")
        response = requests.get(f"{BASE_URL}/api/profile")
        print(f"   Status without token: {response.status_code}")
        
        if response.status_code == 401:
            print("   ✅ Properly protected (401 Unauthorized)")
        else:
            print("   ❌ Endpoint not properly protected")
            
    else:
        print("   ❌ Login failed")
        print(f"   Response: {response.json()}")

if __name__ == "__main__":
    test_auth_system()

