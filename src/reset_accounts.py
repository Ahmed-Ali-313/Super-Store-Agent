"""
Reset script to delete user accounts and sessions (ADMIN ONLY)
Supports:
- Reset all accounts (both customers and admins)
- Reset only customers
- Reset only admins

This module is restricted to admin users only.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import get_session, init_database
from src.models import User, UserSession
from src.auth import login_user


def reset_all_accounts():
    """Delete all users and sessions"""
    db_session = get_session()
    try:
        # Count before deletion
        user_count = db_session.query(User).count()
        session_count = db_session.query(UserSession).count()
        
        # Delete all sessions first
        db_session.query(UserSession).delete()
        print(f"[OK] Deleted {session_count} user sessions")
        
        # Delete all users
        db_session.query(User).delete()
        print(f"[OK] Deleted {user_count} users")
        
        db_session.commit()
        print("\n[RESET] Database reset complete! All accounts deleted.")
        return True
    except Exception as e:
        db_session.rollback()
        print(f"[ERROR] Error: {str(e)}")
        return False
    finally:
        db_session.close()


def reset_customers_only():
    """Delete only customer accounts and their sessions"""
    db_session = get_session()
    try:
        # Get customer user IDs
        customer_ids = [u.user_id for u in db_session.query(User).filter(User.role == "customer").all()]
        
        # Delete sessions for customers
        session_count = db_session.query(UserSession).filter(
            UserSession.user_id.in_(customer_ids)
        ).delete(synchronize_session=False)
        print(f"[OK] Deleted {session_count} customer sessions")
        
        # Delete customer users
        customer_count = db_session.query(User).filter(User.role == "customer").delete()
        print(f"[OK] Deleted {customer_count} customer accounts")
        
        db_session.commit()
        print("\n[RESET] All customer accounts deleted!")
        return True
    except Exception as e:
        db_session.rollback()
        print(f"[ERROR] Error: {str(e)}")
        return False
    finally:
        db_session.close()


def reset_admins_only():
    """Delete only admin accounts and their sessions"""
    db_session = get_session()
    try:
        # Get admin user IDs
        admin_ids = [u.user_id for u in db_session.query(User).filter(User.role == "admin").all()]
        
        # Delete sessions for admins
        session_count = db_session.query(UserSession).filter(
            UserSession.user_id.in_(admin_ids)
        ).delete(synchronize_session=False)
        print(f"[OK] Deleted {session_count} admin sessions")
        
        # Delete admin users
        admin_count = db_session.query(User).filter(User.role == "admin").delete()
        print(f"[OK] Deleted {admin_count} admin accounts")
        
        db_session.commit()
        print("\n[RESET] All admin accounts deleted!")
        return True
    except Exception as e:
        db_session.rollback()
        print(f"[ERROR] Error: {str(e)}")
        return False
    finally:
        db_session.close()


def show_stats():
    """Display current account statistics"""
    db_session = get_session()
    try:
        total_users = db_session.query(User).count()
        customers = db_session.query(User).filter(User.role == "customer").count()
        admins = db_session.query(User).filter(User.role == "admin").count()
        total_sessions = db_session.query(UserSession).count()
        
        print("\n📊 Current Database Statistics:")
        print(f"   Total Users: {total_users}")
        print(f"   Customers: {customers}")
        print(f"   Admins: {admins}")
        print(f"   Total Sessions: {total_sessions}")
        print()
    except Exception as e:
        print(f"Error fetching stats: {str(e)}")
    finally:
        db_session.close()


def reset_database(reset_type: str) -> dict:
    """
    Reset database based on type - API-friendly version
    
    Args:
        reset_type: 'all', 'customers', or 'admins'
    
    Returns:
        dict with success, message, and deleted_count
    """
    db_session = get_session()
    try:
        deleted_count = 0
        
        if reset_type == "all":
            # Count before deletion
            user_count = db_session.query(User).count()
            session_count = db_session.query(UserSession).count()
            
            # Delete all sessions first
            db_session.query(UserSession).delete()
            
            # Delete all users
            db_session.query(User).delete()
            
            deleted_count = user_count
            db_session.commit()
            
            return {
                "success": True,
                "message": f"All accounts deleted successfully. Removed {user_count} users and {session_count} sessions.",
                "deleted_count": deleted_count
            }
        
        elif reset_type == "customers":
            # Get customer user IDs
            customer_ids = [u.user_id for u in db_session.query(User).filter(User.role == "customer").all()]
            
            # Delete sessions for customers
            session_count = db_session.query(UserSession).filter(
                UserSession.user_id.in_(customer_ids)
            ).delete(synchronize_session=False)
            
            # Delete customer users
            customer_count = db_session.query(User).filter(User.role == "customer").delete()
            
            deleted_count = customer_count
            db_session.commit()
            
            return {
                "success": True,
                "message": f"Customer accounts deleted successfully. Removed {customer_count} customers and {session_count} sessions.",
                "deleted_count": deleted_count
            }
        
        elif reset_type == "admins":
            # Get admin user IDs
            admin_ids = [u.user_id for u in db_session.query(User).filter(User.role == "admin").all()]
            
            # Delete sessions for admins
            session_count = db_session.query(UserSession).filter(
                UserSession.user_id.in_(admin_ids)
            ).delete(synchronize_session=False)
            
            # Delete admin users
            admin_count = db_session.query(User).filter(User.role == "admin").delete()
            
            deleted_count = admin_count
            db_session.commit()
            
            return {
                "success": True,
                "message": f"Admin accounts deleted successfully. Removed {admin_count} admins and {session_count} sessions.",
                "deleted_count": deleted_count
            }
        
        else:
            return {
                "success": False,
                "message": f"Invalid reset type: {reset_type}. Must be 'all', 'customers', or 'admins'.",
                "deleted_count": 0
            }
    
    except Exception as e:
        db_session.rollback()
        return {
            "success": False,
            "message": f"Error during reset: {str(e)}",
            "deleted_count": 0
        }
    finally:
        db_session.close()


def main():
    """Main menu - ADMIN ONLY"""
    # Initialize database first
    init_database()
    
    # === ADMIN AUTHENTICATION ===
    print("="*60)
    print("🔐 Account Reset Tool (ADMIN ONLY)")
    print("="*60)
    print("\n🔒 Admin Authentication Required")
    print("-"*60)
    
    admin_user = None
    attempts = 0
    max_attempts = 3
    
    while not admin_user and attempts < max_attempts:
        email = input("\n[EMAIL] Enter admin email: ").strip()
        password = input("[PASSWORD] Enter admin password: ").strip()
        
        result = login_user(email, password)
        
        if result["success"] and result["role"] == "admin":
            print(f"\n[OK] {result['message']}")
            admin_user = result
            print(f"[USER] Authenticated as: {email}")
        else:
            attempts += 1
            if attempts < max_attempts:
                print(f"[ERROR] Access denied. Invalid credentials or not an admin.")
                print(f"Attempts remaining: {max_attempts - attempts}")
            else:
                print(f"[ERROR] Access denied. Maximum attempts exceeded.")
                print("[GOODBYE] Goodbye!")
                return
    
    if not admin_user:
        print("[ERROR] Authentication failed!")
        return
    
    print("="*60)
    
    try:
        while True:
            print("\n" + "="*60)
            print("🔐 Account Reset Tool")
            print("="*60)
            show_stats()
            
            print("Choose an option:")
            print("1. Delete ALL accounts (both customers and admins)")
            print("2. Delete ONLY customer accounts")
            print("3. Delete ONLY admin accounts")
            print("4. View statistics")
            print("5. Logout & Exit")
            print("="*60)
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == "1":
                confirm = input("\n[WARNING] WARNING: This will DELETE ALL ACCOUNTS AND SESSIONS!\nAre you absolutely sure? (type 'yes' to confirm): ").strip().lower()
                if confirm == "yes":
                    print()
                    reset_all_accounts()
                    input("\nPress Enter to continue...")
                else:
                    print("[CANCELLED] Cancelled.")
                    input("\nPress Enter to continue...")
            
            elif choice == "2":
                confirm = input("\n[WARNING] This will DELETE ALL CUSTOMER ACCOUNTS AND SESSIONS!\nAre you absolutely sure? (type 'yes' to confirm): ").strip().lower()
                if confirm == "yes":
                    print()
                    reset_customers_only()
                    input("\nPress Enter to continue...")
                else:
                    print("[CANCELLED] Cancelled.")
                    input("\nPress Enter to continue...")
            
            elif choice == "3":
                confirm = input("\n[WARNING] This will DELETE ALL ADMIN ACCOUNTS AND SESSIONS!\nAre you absolutely sure? (type 'yes' to confirm): ").strip().lower()
                if confirm == "yes":
                    print()
                    reset_admins_only()
                    input("\nPress Enter to continue...")
                else:
                    print("[CANCELLED] Cancelled.")
                    input("\nPress Enter to continue...")
            
            elif choice == "4":
                input("\nPress Enter to continue...")
            
            elif choice == "5":
                print(f"\n[GOODBYE] Logged out. Goodbye!")
                break
            
            else:
                print("[ERROR] Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
            
            # Clear screen (works on Windows)
            os.system("cls")
    
    except (KeyboardInterrupt, EOFError):
        print("\n\n[WARNING] Interrupted by user (Ctrl+C)")
        print("[GOODBYE] Goodbye!")


if __name__ == "__main__":
    main()
