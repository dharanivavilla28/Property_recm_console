# Login System Documentation

## Overview

The application now includes a comprehensive login system with role-based access control for Buyers, Sellers, and Admins.

## Features

### 🔐 Authentication System
- **Password Hashing**: SHA-256 encryption for secure password storage
- **Role-Based Access**: Different menus and permissions for each role
- **Account Creation**: Users can create new accounts for any role
- **Session Management**: Login/logout functionality

### 👥 User Roles

#### 1. **Buyer**
- Login with: Email + Password
- Features:
  - Property search and recommendations
  - View location trends
  - View profile
  - Logout

#### 2. **Seller**
- Login with: Email + Password
- Features:
  - View own properties
  - Add new properties (coming soon)
  - View location trends
  - View profile
  - Logout

#### 3. **Admin**
- Login with: Username + Password
- Features:
  - View database summary
  - Generate visualizations
  - Run statistical analysis
  - Import/export data
  - User management (coming soon)
  - Logout

## Default Credentials

On first run, the system creates default accounts:

### Admin
- **Username**: `admin`
- **Password**: `admin123`

### Seller
- **Email**: `seller@realestate.com`
- **Password**: `seller123`

### Buyer
- **Email**: `buyer@realestate.com`
- **Password**: `buyer123`

⚠️ **Important**: Change these passwords in production!

## Usage

### Starting the Application

1. Run the application:
   ```bash
   python main.py
   ```

2. You'll see the login menu:
   ```
   🔐 LOGIN - REAL ESTATE PROPERTY RECOMMENDATION SYSTEM
   ============================================================
   
   Select your role:
   1. Login as Buyer
   2. Login as Seller
   3. Login as Admin
   4. Create New Account
   5. Exit
   ```

### Creating a New Account

1. Select option 4 from login menu
2. Choose account type (Buyer/Seller/Admin)
3. Fill in required information:
   - **Buyer**: Name, Email, Phone (optional), Password
   - **Seller**: Name, Email, Phone (optional), Company Name, Password
   - **Admin**: Username, Email, Password

### Logging In

1. Select your role (1-3)
2. Enter credentials:
   - **Buyer/Seller**: Email and Password
   - **Admin**: Username and Password
3. Upon successful login, you'll see a welcome message and role-specific menu

### Logging Out

- Select "Logout" option from the main menu
- You'll be returned to the login screen

## Database Schema Updates

The following tables have been updated:

### Buyers Table
- Added `password_hash` column

### Sellers Table
- Added `password_hash` column

### Admins Table
- Already had `password_hash` column

## Migration

If you have an existing database, the system will automatically:
- Add `password_hash` columns to buyers and sellers tables
- Preserve existing data
- Allow you to set passwords for existing accounts

## Security Features

1. **Password Hashing**: All passwords are hashed using SHA-256
2. **No Plain Text Storage**: Passwords are never stored in plain text
3. **Unique Constraints**: Email/username must be unique per role
4. **Session Management**: User sessions are managed securely

## Files Added/Modified

### New Files:
- `auth.py` - Authentication module
- `login.py` - Login interface and account creation
- `LOGIN_SYSTEM.md` - This documentation

### Modified Files:
- `database.py` - Added password_hash columns, migration function
- `main.py` - Integrated login system, role-based menus

## Troubleshooting

### Can't Login
- Verify you're using the correct email/username for your role
- Check password (case-sensitive)
- Try creating a new account if you forgot credentials

### Migration Issues
- If migration fails, the system will continue to work
- You can manually add password_hash columns if needed

### Forgot Password
- Currently, password reset is not implemented
- Create a new account with a different email/username
- Or contact admin to reset (manual database update required)

## Future Enhancements

- Password reset functionality
- Email verification
- Two-factor authentication
- Password strength requirements
- Account lockout after failed attempts
- User profile management
- Password change functionality

## Code Examples

### Creating an Account Programmatically

```python
from auth import Authentication
from database import Database

db = Database()
auth = Authentication(db)

# Create buyer account
buyer_id = auth.create_buyer_account(
    name="John Doe",
    email="john@example.com",
    phone="1234567890",
    password="securepassword123"
)

# Create seller account
seller_id = auth.create_seller_account(
    name="Jane Smith",
    email="jane@example.com",
    phone="0987654321",
    company_name="Smith Realty",
    password="securepassword123"
)

# Create admin account
admin_id = auth.create_admin_account(
    username="admin2",
    email="admin2@example.com",
    password="securepassword123"
)
```

### Logging In Programmatically

```python
# Login as buyer
if auth.login_buyer("john@example.com", "securepassword123"):
    user = auth.get_current_user()
    print(f"Logged in as: {user['name']}")

# Login as seller
if auth.login_seller("jane@example.com", "securepassword123"):
    user = auth.get_current_user()
    print(f"Logged in as: {user['name']}")

# Login as admin
if auth.login_admin("admin2", "securepassword123"):
    user = auth.get_current_user()
    print(f"Logged in as: {user['username']}")
```

