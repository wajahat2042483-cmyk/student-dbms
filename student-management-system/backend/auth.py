import bcrypt
import sqlite3
from functools import wraps
from flask import session, redirect, url_for
from backend.models import get_db_connection
from datetime import datetime

def verify_password(plain_password, hashed_password):
    """Verify a password against its hash"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password)

def hash_password(password):
    """Hash a password"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def authenticate_admin(username, password):
    """Authenticate an admin user"""
    conn = get_db_connection()
    admin = conn.execute('SELECT * FROM admins WHERE username = ?', (username,)).fetchone()
    
    if admin and verify_password(password, admin['password_hash']):
        # Update last login
        conn.execute('UPDATE admins SET last_login = ? WHERE id = ?', 
                    (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), admin['id']))
        conn.commit()
        conn.close()
        return {
            'id': admin['id'],
            'username': admin['username'],
            'full_name': admin['full_name'],
            'email': admin['email']
        }
    
    conn.close()
    return None

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_admin():
    """Get the current logged in admin"""
    if 'admin_id' in session:
        conn = get_db_connection()
        admin = conn.execute('SELECT * FROM admins WHERE id = ?', 
                           (session['admin_id'],)).fetchone()
        conn.close()
        return admin
    return None

def change_password(admin_id, old_password, new_password):
    """Change admin password"""
    conn = get_db_connection()
    admin = conn.execute('SELECT * FROM admins WHERE id = ?', (admin_id,)).fetchone()
    
    if admin and verify_password(old_password, admin['password_hash']):
        new_hash = hash_password(new_password)
        conn.execute('UPDATE admins SET password_hash = ? WHERE id = ?', 
                    (new_hash, admin_id))
        conn.commit()
        conn.close()
        return True
    
    conn.close()
    return False

def update_admin_profile(admin_id, full_name, email, photo_path=None):
    """Update admin profile information"""
    conn = get_db_connection()
    
    if photo_path:
        conn.execute('''
            UPDATE admins 
            SET full_name = ?, email = ?, photo_path = ?
            WHERE id = ?
        ''', (full_name, email, photo_path, admin_id))
    else:
        conn.execute('''
            UPDATE admins 
            SET full_name = ?, email = ?
            WHERE id = ?
        ''', (full_name, email, admin_id))
    
    conn.commit()
    conn.close()
    return True

def change_username(admin_id, new_username):
    """Change admin username"""
    conn = get_db_connection()
    
    # Check if username already exists
    existing = conn.execute('SELECT id FROM admins WHERE username = ? AND id != ?', 
                          (new_username, admin_id)).fetchone()
    
    if existing:
        conn.close()
        return False
    
    conn.execute('UPDATE admins SET username = ? WHERE id = ?', (new_username, admin_id))
    conn.commit()
    conn.close()
    return True
