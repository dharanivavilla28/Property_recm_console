"""
Authentication module for login system
Supports Buyer, Admin, and Seller roles
"""
import hashlib
import sqlite3
from database import Database

class Authentication:
    def __init__(self, db):
        self.db = db
        self.current_user = None
        self.current_role = None
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, password_hash):
        """Verify password against hash"""
        return self.hash_password(password) == password_hash
    
    def create_buyer_account(self, name, email, phone, password):
        """Create a new buyer account"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO buyers (name, email, phone, password_hash)
                VALUES (?, ?, ?, ?)
            ''', (name, email, phone, password_hash))
            buyer_id = cursor.lastrowid
            conn.commit()
            return buyer_id
        except sqlite3.IntegrityError:
            return None  # Email already exists
        finally:
            self.db.close()
    
    def create_seller_account(self, name, email, phone, company_name, password):
        """Create a new seller account"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO sellers (name, email, phone, company_name, password_hash)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, phone, company_name, password_hash))
            seller_id = cursor.lastrowid
            conn.commit()
            return seller_id
        except sqlite3.IntegrityError:
            return None  # Email already exists
        finally:
            self.db.close()
    
    def create_admin_account(self, username, email, password):
        """Create a new admin account"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO admins (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            admin_id = cursor.lastrowid
            conn.commit()
            return admin_id
        except sqlite3.IntegrityError:
            return None  # Username/email already exists
        finally:
            self.db.close()
    
    def login_buyer(self, email, password):
        """Login as buyer"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            # Check if password_hash column exists
            cursor.execute("PRAGMA table_info(buyers)")
            columns = [col[1] for col in cursor.fetchall()]
            
            if 'password_hash' not in columns:
                # Column doesn't exist, migrate first
                cursor.execute('ALTER TABLE buyers ADD COLUMN password_hash TEXT')
                conn.commit()
            
            # Now try to select
            cursor.execute('SELECT buyer_id, name, email, password_hash FROM buyers WHERE email = ?', (email,))
            buyer = cursor.fetchone()
            
            if not buyer:
                return False  # Account doesn't exist
            
            # Check if password_hash is None or empty (old account without password)
            if buyer['password_hash'] is None or buyer['password_hash'] == '':
                print("⚠️  This account has no password set. Please use the reset_passwords.py script.")
                return False
            
            # Verify password
            if self.verify_password(password, buyer['password_hash']):
                self.current_user = {
                    'id': buyer['buyer_id'],
                    'name': buyer['name'],
                    'email': buyer['email'],
                    'role': 'buyer'
                }
                self.current_role = 'buyer'
                return True
            else:
                return False  # Password doesn't match
                
        except Exception as e:
            print(f"⚠️  Login error: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            self.db.close()
        
        return False
    
    def login_seller(self, email, password):
        """Login as seller"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            # Check if password_hash column exists
            cursor.execute("PRAGMA table_info(sellers)")
            columns = [col[1] for col in cursor.fetchall()]
            
            if 'password_hash' not in columns:
                # Column doesn't exist, migrate first
                cursor.execute('ALTER TABLE sellers ADD COLUMN password_hash TEXT')
                conn.commit()
            
            # Now try to select
            cursor.execute('SELECT seller_id, name, email, password_hash FROM sellers WHERE email = ?', (email,))
            seller = cursor.fetchone()
            
            if not seller:
                return False  # Account doesn't exist
            
            # Check if password_hash is None or empty (old account without password)
            if seller['password_hash'] is None or seller['password_hash'] == '':
                print("⚠️  This account has no password set. Please use the reset_passwords.py script.")
                return False
            
            # Verify password
            if self.verify_password(password, seller['password_hash']):
                self.current_user = {
                    'id': seller['seller_id'],
                    'name': seller['name'],
                    'email': seller['email'],
                    'role': 'seller'
                }
                self.current_role = 'seller'
                return True
            else:
                return False  # Password doesn't match
                
        except Exception as e:
            print(f"⚠️  Login error: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            self.db.close()
        
        return False
    
    def login_admin(self, username, password):
        """Login as admin"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        cursor.execute('SELECT admin_id, username, email, password_hash FROM admins WHERE username = ?', (username,))
        admin = cursor.fetchone()
        self.db.close()
        
        if admin and self.verify_password(password, admin['password_hash']):
            self.current_user = {
                'id': admin['admin_id'],
                'username': admin['username'],
                'email': admin['email'],
                'role': 'admin'
            }
            self.current_role = 'admin'
            return True
        return False
    
    def logout(self):
        """Logout current user"""
        self.current_user = None
        self.current_role = None
    
    def is_logged_in(self):
        """Check if user is logged in"""
        return self.current_user is not None
    
    def get_current_user(self):
        """Get current logged in user info"""
        return self.current_user

