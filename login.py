"""
Login interface for the application
"""
from auth import Authentication
from database import Database

def display_login_menu():
    """Display login menu"""
    print("\n" + "="*60)
    print("🔐 LOGIN - REAL ESTATE PROPERTY RECOMMENDATION SYSTEM")
    print("="*60)
    print("\nSelect your role:")
    print("1. Login as Buyer")
    print("2. Login as Seller")
    print("3. Login as Admin")
    print("4. Create New Account")
    print("5. Exit")
    print("-"*60)

def create_account(db, auth):
    """Create new account"""
    print("\n" + "="*60)
    print("📝 CREATE NEW ACCOUNT")
    print("="*60)
    
    print("\nSelect account type:")
    print("1. Buyer Account")
    print("2. Seller Account")
    print("3. Admin Account")
    print("4. Back to Login")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        print("\n--- Create Buyer Account ---")
        name = input("Full Name: ").strip()
        email = input("Email: ").strip()
        phone = input("Phone (optional): ").strip() or None
        password = input("Password: ").strip()
        
        if not name or not email or not password:
            print("❌ Name, email, and password are required!")
            return False
        
        buyer_id = auth.create_buyer_account(name, email, phone, password)
        if buyer_id:
            print(f"\n✓ Buyer account created successfully! (ID: {buyer_id})")
            print("   You can now login with your email and password.")
            return True
        else:
            print("\n❌ Account creation failed! Email may already exist.")
            return False
    
    elif choice == '2':
        print("\n--- Create Seller Account ---")
        name = input("Full Name: ").strip()
        email = input("Email: ").strip()
        phone = input("Phone (optional): ").strip() or None
        company_name = input("Company Name: ").strip()
        password = input("Password: ").strip()
        
        if not name or not email or not company_name or not password:
            print("❌ Name, email, company name, and password are required!")
            return False
        
        seller_id = auth.create_seller_account(name, email, phone, company_name, password)
        if seller_id:
            print(f"\n✓ Seller account created successfully! (ID: {seller_id})")
            print("   You can now login with your email and password.")
            return True
        else:
            print("\n❌ Account creation failed! Email may already exist.")
            return False
    
    elif choice == '3':
        print("\n--- Create Admin Account ---")
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = input("Password: ").strip()
        
        if not username or not email or not password:
            print("❌ Username, email, and password are required!")
            return False
        
        admin_id = auth.create_admin_account(username, email, password)
        if admin_id:
            print(f"\n✓ Admin account created successfully! (ID: {admin_id})")
            print("   You can now login with your username and password.")
            return True
        else:
            print("\n❌ Account creation failed! Username/email may already exist.")
            return False
    
    return False

def login_interface(db):
    """Main login interface"""
    auth = Authentication(db)
    
    while True:
        display_login_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            # Login as Buyer
            print("\n--- Buyer Login ---")
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            
            if auth.login_buyer(email, password):
                print(f"\n✓ Login successful! Welcome, {auth.current_user['name']}!")
                return auth
            else:
                print("\n❌ Invalid email or password!")
                input("Press Enter to continue...")
        
        elif choice == '2':
            # Login as Seller
            print("\n--- Seller Login ---")
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            
            if auth.login_seller(email, password):
                print(f"\n✓ Login successful! Welcome, {auth.current_user['name']}!")
                return auth
            else:
                print("\n❌ Invalid email or password!")
                input("Press Enter to continue...")
        
        elif choice == '3':
            # Login as Admin
            print("\n--- Admin Login ---")
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            
            if auth.login_admin(username, password):
                print(f"\n✓ Login successful! Welcome, {auth.current_user['username']}!")
                return auth
            else:
                print("\n❌ Invalid username or password!")
                input("Press Enter to continue...")
        
        elif choice == '4':
            # Create new account
            create_account(db, auth)
            input("\nPress Enter to continue...")
        
        elif choice == '5':
            print("\n👋 Goodbye!")
            return None
        
        else:
            print("\n⚠️  Invalid choice. Please enter 1-5.")
            input("Press Enter to continue...")

def display_default_credentials():
    """Display default credentials for testing"""
    print("\n" + "="*60)
    print("📋 DEFAULT CREDENTIALS (for testing)")
    print("="*60)
    print("\nAdmin:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\nSeller:")
    print("   Email: seller@realestate.com")
    print("   Password: seller123")
    print("\nBuyer:")
    print("   Email: buyer@realestate.com")
    print("   Password: buyer123")
    print("="*60)

