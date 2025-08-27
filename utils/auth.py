import os
import sqlite3
import jwt
import bcrypt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app
from typing import Optional, Dict, Any
import json

# Database setup
DB_PATH = "users.db"

def init_database():
    """Initialize the SQLite database for user management"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    # Create user_sessions table for tracking active sessions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            token_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create user_activity table for audit trail
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            activity_type TEXT NOT NULL,
            details TEXT,
            ip_address TEXT,
            user_agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_jwt_secret() -> str:
    """Get JWT secret from environment or use default"""
    return os.environ.get("JWT_SECRET", "your-secret-key-change-in-production")

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_user(username: str, email: str, password: str, role: str = "user") -> Dict[str, Any]:
    """Create a new user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            return {"success": False, "message": "Username or email already exists"}
        
        # Hash password and create user
        password_hash = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, email, password_hash, role)
        )
        user_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": "User created successfully",
            "user_id": user_id,
            "username": username,
            "email": email,
            "role": role
        }
    except Exception as e:
        return {"success": False, "message": f"Error creating user: {str(e)}"}

def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticate a user and return user data if successful"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, username, email, password_hash, role FROM users WHERE username = ? AND is_active = 1",
            (username,)
        )
        user_data = cursor.fetchone()
        
        if user_data and verify_password(password, user_data[3]):
            # Update last login
            cursor.execute(
                "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                (user_data[0],)
            )
            
            # Log activity
            cursor.execute(
                "INSERT INTO user_activity (user_id, activity_type, ip_address, user_agent) VALUES (?, ?, ?, ?)",
                (user_data[0], "login", request.remote_addr, request.headers.get('User-Agent', ''))
            )
            
            conn.commit()
            conn.close()
            
            return {
                "id": user_data[0],
                "username": user_data[1],
                "email": user_data[2],
                "role": user_data[4]
            }
        
        conn.close()
        return None
    except Exception as e:
        return None

def generate_jwt_token(user_data: Dict[str, Any]) -> str:
    """Generate a JWT token for a user"""
    payload = {
        "user_id": user_data["id"],
        "username": user_data["username"],
        "email": user_data["email"],
        "role": user_data["role"],
        "exp": datetime.utcnow() + timedelta(hours=24),  # 24 hour expiry
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, get_jwt_secret(), algorithm="HS256")

def validate_jwt_token(token: str) -> Optional[dict]:
    """Validate JWT token and return payload if valid"""
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def jwt_required(f):
    """Decorator for JWT authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({"status": "error", "message": "Invalid token format"}), 401
        
        if not token:
            return jsonify({"status": "error", "message": "Token is missing"}), 401
        
        try:
            payload = validate_jwt_token(token)
            if payload is None:
                return jsonify({"status": "error", "message": "Invalid or expired token"}), 401
            
            # Add user info to request context
            request.current_user = payload
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"status": "error", "message": "Token validation failed"}), 401
    
    return decorated_function

def optional_jwt_required(f):
    """Decorator for optional JWT authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                pass
        
        if token:
            try:
                payload = validate_jwt_token(token)
                if payload:
                    request.current_user = payload
            except Exception:
                pass
        
        return f(*args, **kwargs)
    return decorated_function

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user data by ID"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, username, email, role, created_at, last_login FROM users WHERE id = ? AND is_active = 1",
            (user_id,)
        )
        user_data = cursor.fetchone()
        conn.close()
        
        if user_data:
            return {
                "id": user_data[0],
                "username": user_data[1],
                "email": user_data[2],
                "role": user_data[3],
                "created_at": user_data[4],
                "last_login": user_data[5]
            }
        return None
    except Exception:
        return None

def log_user_activity(user_id: int, activity_type: str, details: str = None):
    """Log user activity for audit trail"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO user_activity (user_id, activity_type, details, ip_address, user_agent) VALUES (?, ?, ?, ?, ?)",
            (user_id, activity_type, details, request.remote_addr, request.headers.get('User-Agent', ''))
        )
        
        conn.commit()
        conn.close()
    except Exception:
        pass  # Don't fail if logging fails

def get_user_activity(user_id: int, limit: int = 50) -> list:
    """Get user activity history"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT activity_type, details, ip_address, created_at FROM user_activity WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
        
        activities = []
        for row in cursor.fetchall():
            activities.append({
                "activity_type": row[0],
                "details": row[1],
                "ip_address": row[2],
                "created_at": row[3]
            })
        
        conn.close()
        return activities
    except Exception:
        return []

# Initialize database when module is imported
init_database()


