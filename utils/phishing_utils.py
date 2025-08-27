import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import re
import urllib.parse
import pickle
import os


def extract_url_features(url: str) -> Dict[str, float]:
    """Extract features from a URL for phishing detection"""
    features = {}
    
    # Basic URL features
    features['length'] = len(url)
    features['num_dots'] = url.count('.')
    features['num_dashes'] = url.count('-')
    features['num_underscores'] = url.count('_')
    features['num_slashes'] = url.count('/')
    features['num_question_marks'] = url.count('?')
    features['num_equal_signs'] = url.count('=')
    features['num_at_symbols'] = url.count('@')
    features['num_exclamation_marks'] = url.count('!')
    features['num_spaces'] = url.count(' ')
    features['num_tildes'] = url.count('~')
    features['num_commas'] = url.count(',')
    features['num_plus_signs'] = url.count('+')
    features['num_asterisks'] = url.count('*')
    features['num_hashes'] = url.count('#')
    features['num_dollar_signs'] = url.count('$')
    features['num_percent_signs'] = url.count('%')
    
    # Domain features
    try:
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc.lower()
        features['domain_length'] = len(domain)
        features['subdomain_count'] = domain.count('.')
        features['has_ip'] = bool(re.match(r'^\d+\.\d+\.\d+\.\d+$', domain))
    except:
        features['domain_length'] = 0
        features['subdomain_count'] = 0
        features['has_ip'] = False
    
    # Suspicious keywords
    suspicious_keywords = [
        'secure', 'account', 'banking', 'update', 'verify', 'login', 'signin',
        'password', 'credit', 'card', 'paypal', 'ebay', 'amazon', 'apple',
        'microsoft', 'google', 'facebook', 'twitter', 'instagram', 'linkedin'
    ]
    
    url_lower = url.lower()
    features['suspicious_keywords'] = sum(1 for keyword in suspicious_keywords if keyword in url_lower)
    
    # Digit features
    features['num_digits'] = sum(c.isdigit() for c in url)
    features['digit_ratio'] = features['num_digits'] / max(len(url), 1)
    
    # Letter features
    features['num_letters'] = sum(c.isalpha() for c in url)
    features['letter_ratio'] = features['num_letters'] / max(len(url), 1)
    
    # Special character features
    features['special_char_ratio'] = (features['length'] - features['num_digits'] - features['num_letters']) / max(features['length'], 1)
    
    return features


def load_or_create_phishing_model() -> Tuple[RandomForestClassifier, List[str]]:
    """Load existing phishing model or create a new one"""
    model_path = "phishing_model.pkl"
    feature_names_path = "feature_names.pkl"
    
    if os.path.exists(model_path) and os.path.exists(feature_names_path):
        try:
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            with open(feature_names_path, 'rb') as f:
                feature_names = pickle.load(f)
            return model, feature_names
        except:
            pass
    
    # Create a simple model with sample data
    print("Creating new phishing detection model...")
    
    # Sample training data
    sample_urls = [
        "https://google.com",
        "https://facebook.com",
        "https://amazon.com",
        "https://secure-bank.com/verify",
        "https://paypal.com/login",
        "http://192.168.1.1/login",
        "https://suspicious-site.com/update",
        "http://fake-bank.com/secure",
        "https://legitimate-site.com",
        "http://phishing-site.com/account"
    ]
    
    sample_labels = [0, 0, 0, 1, 0, 1, 1, 1, 0, 1]  # 0 = legitimate, 1 = phishing
    
    # Extract features
    features_list = []
    for url in sample_urls:
        features = extract_url_features(url)
        features_list.append(features)
    
    # Convert to DataFrame
    df = pd.DataFrame(features_list)
    feature_names = list(df.columns)
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(df, sample_labels)
    
    # Save model
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    with open(feature_names_path, 'wb') as f:
        pickle.dump(feature_names, f)
    
    return model, feature_names


def score_urls_with_model(csv_buffer, model: RandomForestClassifier, feature_names: List[str]) -> List[Dict[str, Any]]:
    """Score URLs from CSV file using the phishing model"""
    try:
        df = pd.read_csv(csv_buffer)
        
        if 'url' not in df.columns:
            raise ValueError("CSV must contain 'url' column")
        
        results = []
        for _, row in df.iterrows():
            url = str(row['url'])
            features = extract_url_features(url)
            
            # Create feature vector
            feature_vector = [features.get(name, 0.0) for name in feature_names]
            
            # Predict
            if hasattr(model, 'predict_proba'):
                risk_score = float(model.predict_proba([feature_vector])[0][1])
            else:
                risk_score = float(model.predict([feature_vector])[0])
            
            prediction = "phishing" if risk_score >= 0.5 else "legit"
            
            results.append({
                'url': url,
                'risk_score': risk_score,
                'prediction': prediction
            })
        
        return results
    except Exception as e:
        print(f"Error processing URLs: {e}")
        return []


