"""
Utility script to reset/set passwords for default accounts
Run this if you're having login issues
"""
from database import Database
import hashlib

def reset_default_passwords():
    """Reset passwords for default accounts"""
    db = Database()
    conn = db.connect()
    cursor = conn.cursor()
    
    print("="*60)
    print("RESET DEFAULT PASSWORDS")
    print("="*60)
    
    # Hash passwords
    admin_password = 'admin123'
    seller_password = 'seller123'
    buyer_password = 'buyer123'
    
    admin_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    seller_hash = hashlib.sha256(seller_password.encode()).hexdigest()
    buyer_hash = hashlib.sha256(buyer_password.encode()).hexdigest()
    
    try:
        # Ensure password_hash column exists
        cursor.execute("PRAGMA table_info(buyers)")
        buyers_columns = [col[1] for col in cursor.fetchall()]
        if 'password_hash' not in buyers_columns:
            cursor.execute('ALTER TABLE buyers ADD COLUMN password_hash TEXT')
            print("[OK] Added password_hash to buyers table")
        
        cursor.execute("PRAGMA table_info(sellers)")
        sellers_columns = [col[1] for col in cursor.fetchall()]
        if 'password_hash' not in sellers_columns:
            cursor.execute('ALTER TABLE sellers ADD COLUMN password_hash TEXT')
            print("[OK] Added password_hash to sellers table")
        
        # Update/Create Admin
        cursor.execute('SELECT admin_id FROM admins WHERE username = ?', ('admin',))
        admin = cursor.fetchone()
        if admin:
            cursor.execute('UPDATE admins SET password_hash = ? WHERE username = ?', 
                         (admin_hash, 'admin'))
            print("[OK] Added password_hash to buyers table")
        
        # Update/Create Admin
        cursor.execute('SELECT admin_id FROM admins WHERE username = ?', ('admin',))
        admin = cursor.fetchone()
        if admin:
            cursor.execute('UPDATE admins SET password_hash = ? WHERE username = ?', 
                         (admin_hash, 'admin'))
            print("[OK] Updated admin password (username: admin, password: admin123)")
        else:
            cursor.execute('''
                INSERT INTO admins (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', ('admin', 'admin@realestate.com', admin_hash))
            print("[OK] Created admin account (username: admin, password: admin123)")
        
        # Update/Create Seller
        cursor.execute('SELECT seller_id FROM sellers WHERE email = ?', ('seller@realestate.com',))
        seller = cursor.fetchone()
        if seller:
            cursor.execute('UPDATE sellers SET password_hash = ? WHERE email = ?', 
                         (seller_hash, 'seller@realestate.com'))
            print("[OK] Updated seller password (email: seller@realestate.com, password: seller123)")
        else:
            cursor.execute('''
                INSERT INTO sellers (name, email, phone, company_name, password_hash)
                VALUES (?, ?, ?, ?, ?)
            ''', ('Default Seller', 'seller@realestate.com', '9876543210', 'Default Realty', seller_hash))
            print("[OK] Created seller account (email: seller@realestate.com, password: seller123)")
        
        # Update/Create Buyer
        cursor.execute('SELECT buyer_id FROM buyers WHERE email = ?', ('buyer@realestate.com',))
        buyer = cursor.fetchone()
        if buyer:
            cursor.execute('UPDATE buyers SET password_hash = ? WHERE email = ?', 
                         (buyer_hash, 'buyer@realestate.com'))
            print("[OK] Updated buyer password (email: buyer@realestate.com, password: buyer123)")
        else:
            cursor.execute('''
                INSERT INTO buyers (name, email, phone, password_hash)
                VALUES (?, ?, ?, ?)
            ''', ('Default Buyer', 'buyer@realestate.com', '9876543211', buyer_hash))
            print("[OK] Created buyer account (email: buyer@realestate.com, password: buyer123)")
        
        conn.commit()
        print("\n" + "="*60)
        print("[SUCCESS] All default passwords have been set/reset!")
        print("="*60)
        print("\nDefault Credentials:")
        print("  Admin:  username='admin', password='admin123'")
        print("  Seller: email='seller@realestate.com', password='seller123'")
        print("  Buyer:  email='buyer@realestate.com', password='buyer123'")
        print("="*60)
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        conn.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_default_passwords()

