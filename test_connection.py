#!/usr/bin/env python3
"""
Test script to verify frontend-backend connection
"""

import requests
import json
import time
import os

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_health_check():
    """Test if the backend is running"""
    print("🔍 Testing backend health...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running: {data.get('message', 'OK')}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to backend: {e}")
        return False

def test_ui_endpoint():
    """Test if the UI endpoint is accessible"""
    print("\n🌐 Testing UI endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/ui", timeout=5)
        if response.status_code == 200:
            print("✅ UI endpoint is accessible")
            return True
        else:
            print(f"❌ UI endpoint returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot access UI endpoint: {e}")
        return False

def test_transaction_upload():
    """Test transaction upload endpoint"""
    print("\n📊 Testing transaction upload...")
    
    # Create sample transaction data
    sample_data = """from_account,to_account,amount,timestamp
account_001,account_002,1000.00,2024-01-01T10:00:00
account_002,account_003,500.00,2024-01-01T10:05:00
account_003,account_004,750.00,2024-01-01T10:10:00
account_001,account_005,2000.00,2024-01-01T10:15:00
account_005,account_006,300.00,2024-01-01T10:20:00"""
    
    try:
        files = {'file': ('test_transactions.csv', sample_data, 'text/csv')}
        response = requests.post(f"{API_BASE}/upload-transactions", files=files, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Transaction upload successful")
                print(f"   - Clusters detected: {data['data'].get('clusters_detected', 0)}")
                print(f"   - Fraud nodes: {len(data['data'].get('fraud_nodes', []))}")
                print(f"   - Method used: {data['data'].get('method_used', 'unknown')}")
                return data['data'].get('run_id')
            else:
                print(f"❌ Transaction upload failed: {data.get('message', 'Unknown error')}")
                return None
        else:
            print(f"❌ Transaction upload returned status {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Transaction upload error: {e}")
        return None

def test_url_upload():
    """Test URL upload endpoint"""
    print("\n🔗 Testing URL upload...")
    
    # Create sample URL data
    sample_data = """url
https://example.com/login
https://secure-bank.com/verify
http://suspicious-site.com/update
https://legitimate-site.com
http://192.168.1.1/login"""
    
    try:
        files = {'file': ('test_urls.csv', sample_data, 'text/csv')}
        response = requests.post(f"{API_BASE}/upload-url-file", files=files, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                results = data['data'].get('results', [])
                phishing_count = sum(1 for r in results if r.get('prediction') == 'phishing')
                print("✅ URL upload successful")
                print(f"   - URLs analyzed: {len(results)}")
                print(f"   - Phishing detected: {phishing_count}")
                return data['data'].get('run_id')
            else:
                print(f"❌ URL upload failed: {data.get('message', 'Unknown error')}")
                return None
        else:
            print(f"❌ URL upload returned status {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ URL upload error: {e}")
        return None

def test_chat_endpoint():
    """Test chat endpoint"""
    print("\n💬 Testing chat endpoint...")
    
    try:
        payload = {"message": "What suspicious accounts were detected?"}
        response = requests.post(f"{API_BASE}/chat", json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Chat endpoint working")
                print(f"   - Response: {data['data'].get('response', 'No response')[:100]}...")
                return True
            else:
                print(f"❌ Chat failed: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ Chat returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Chat error: {e}")
        return False

def test_quantum_dashboard(run_id):
    """Test quantum dashboard endpoint"""
    if not run_id:
        print("\n⚛️ Skipping quantum dashboard test (no run_id)")
        return False
    
    print(f"\n⚛️ Testing quantum dashboard for run {run_id}...")
    
    try:
        response = requests.get(f"{API_BASE}/quantum-dashboard/{run_id}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Quantum dashboard accessible")
                dashboard_url = data['data'].get('dashboard_url', '')
                if dashboard_url:
                    print(f"   - Dashboard URL: {dashboard_url}")
                return True
            else:
                print(f"⚠️ Quantum dashboard: {data.get('message', 'No quantum data available')}")
                return False
        elif response.status_code == 404:
            print("⚠️ Quantum dashboard not available (no quantum data)")
            return False
        else:
            print(f"❌ Quantum dashboard returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Quantum dashboard error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Quantum Fraud Detection System")
    print("=" * 50)
    
    # Test backend health
    if not test_health_check():
        print("\n❌ Backend is not running. Please start the Flask server first:")
        print("   python app.py")
        return
    
    # Test UI endpoint
    test_ui_endpoint()
    
    # Test transaction upload
    txn_run_id = test_transaction_upload()
    
    # Test URL upload
    url_run_id = test_url_upload()
    
    # Test chat endpoint
    test_chat_endpoint()
    
    # Test quantum dashboard
    test_quantum_dashboard(txn_run_id)
    
    print("\n" + "=" * 50)
    print("🎉 Connection test completed!")
    print(f"\n📱 To access the 3D interface, open: {BASE_URL}/ui")
    print(f"🔧 API base URL: {API_BASE}")
    
    if txn_run_id:
        print(f"📊 Transaction run ID: {txn_run_id}")
    if url_run_id:
        print(f"🔗 URL run ID: {url_run_id}")

if __name__ == "__main__":
    main()

