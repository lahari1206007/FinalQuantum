#!/usr/bin/env python3
"""
Test script to verify chart data structure and preparation
"""

import json
import requests
import pandas as pd
from io import BytesIO

def test_backend_data():
    """Test the backend to see what data structure is returned"""
    
    # Test with a sample CSV
    csv_content = """from_account,to_account,amount,timestamp
A001,A002,100.50,2024-01-01 10:00:00
A002,A003,250.75,2024-01-01 10:05:00
A003,A001,75.25,2024-01-01 10:10:00
A001,A004,500.00,2024-01-01 10:15:00
A004,A002,125.00,2024-01-01 10:20:00"""
    
    # Create a file-like object
    files = {'file': ('test_transactions.csv', csv_content, 'text/csv')}
    
    try:
        # Make request to backend
        response = requests.post('http://localhost:5000/api/upload-transactions', files=files)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Backend response successful!")
            print(f"Status: {data.get('status')}")
            print(f"Message: {data.get('message')}")
            
            # Print the data structure
            print("\n📊 Response data structure:")
            print(json.dumps(data.get('data', {}), indent=2))
            
            # Test the data preparation functions
            test_data_preparation(data.get('data', {}))
            
        else:
            print(f"❌ Backend request failed: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Make sure the Flask app is running on port 5000.")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_data_preparation(data):
    """Test the data preparation functions"""
    
    print("\n🧪 Testing data preparation functions:")
    
    # Test network data
    network_data = prepare_network_data(data)
    print(f"Network data: {network_data}")
    
    # Test fraud data
    fraud_data = prepare_fraud_data(data)
    print(f"Fraud data: {fraud_data}")
    
    # Test quantum data
    quantum_data = prepare_quantum_data(data)
    print(f"Quantum data: {quantum_data}")
    
    # Test risk data
    risk_data = prepare_risk_data(data)
    print(f"Risk data: {risk_data}")

def prepare_network_data(data):
    """Prepare network data for charts (Python equivalent of JS function)"""
    summary = data.get('summary', {})
    fraud_nodes = data.get('fraud_nodes', [])
    
    return {
        'totalNodes': summary.get('num_nodes', 0),
        'totalEdges': summary.get('num_edges', 0),
        'fraudNodes': len(fraud_nodes),
        'clusters': data.get('clusters_detected', 0),
        'method': data.get('method_used', 'unknown')
    }

def prepare_fraud_data(data):
    """Prepare fraud data for charts"""
    fraud_analysis = data.get('fraud_analysis', {})
    summary = data.get('summary', {})
    
    total_nodes = summary.get('num_nodes', 0)
    fraud_nodes = len(data.get('fraud_nodes', []))
    high_degree_nodes = len(fraud_analysis.get('high_degree_nodes', set()))
    high_value_nodes = len(fraud_analysis.get('high_value_nodes', set()))
    suspicious_nodes = high_degree_nodes + high_value_nodes
    legitimate_nodes = max(0, total_nodes - fraud_nodes - suspicious_nodes)
    
    return {
        'legitimate': legitimate_nodes,
        'suspicious': suspicious_nodes,
        'fraudulent': fraud_nodes,
        'total': total_nodes
    }

def prepare_quantum_data(data):
    """Prepare quantum data for charts"""
    optimization_summary = data.get('optimization_summary', {})
    
    if optimization_summary.get('optimization_progress'):
        progress = optimization_summary['optimization_progress']
        return {
            'iterations': list(range(1, len(progress) + 1)),
            'costs': [p.get('cost', p.get('value', 0.5)) for p in progress],
            'energy': [p.get('energy', 0.0) for p in progress],
            'convergence': optimization_summary.get('convergence_rate', 0.0)
        }
    
    return {
        'iterations': [1, 2, 3, 4, 5],
        'costs': [0.8, 0.6, 0.4, 0.3, 0.2],
        'energy': [0.5, 0.4, 0.3, 0.2, 0.1],
        'convergence': 0.85
    }

def prepare_risk_data(data):
    """Prepare risk data for charts"""
    fraud_analysis = data.get('fraud_analysis', {})
    optimization_summary = data.get('optimization_summary', {})
    summary = data.get('summary', {})
    
    total_nodes = summary.get('num_nodes', 0)
    fraud_nodes = len(data.get('fraud_nodes', []))
    
    if optimization_summary.get('risk_distribution'):
        risk_dist = optimization_summary['risk_distribution']
        return {
            'labels': ['Low', 'Medium', 'High', 'Critical'],
            'values': [
                risk_dist.get('low', 0),
                risk_dist.get('medium', 0),
                risk_dist.get('high', 0),
                risk_dist.get('critical', fraud_nodes)
            ]
        }
    
    high_degree_nodes = len(fraud_analysis.get('high_degree_nodes', set()))
    high_value_nodes = len(fraud_analysis.get('high_value_nodes', set()))
    
    high_risk = fraud_nodes
    medium_risk = high_degree_nodes + high_value_nodes
    low_risk = max(0, total_nodes - high_risk - medium_risk)
    
    return {
        'labels': ['Low', 'Medium', 'High', 'Critical'],
        'values': [low_risk, medium_risk, high_risk, fraud_nodes]
    }

if __name__ == "__main__":
    print("🚀 Testing Quantum Fraud Detection Backend")
    print("=" * 50)
    test_backend_data()
