"""
Superstore Agent Launcher
Choose between Customer or Admin agent
"""
import sys

def main():
    print("="*60)
    print("[STORE] Superstore Agent System")
    print("="*60)
    print("\nWhich agent would you like to run?\n")
    print("1. [CUSTOMER] Customer Agent - Browse and search products")
    print("2. [ADMIN] Admin Agent - Manage inventory (update/add/delete)")
    print("3. [EXIT] Exit")
    print("="*60)
    
    while True:
        choice = input("\nEnter your choice (1/2/3): ").strip()
        
        if choice == '1':
            print("\n[CUSTOMER] Launching Customer Agent...\n")
            from src import agent_customer
            import asyncio
            asyncio.run(agent_customer.main())
            break
        elif choice == '2':
            print("\n[ADMIN] Launching Admin Agent...\n")
            from src import agent_admin
            import asyncio
            asyncio.run(agent_admin.main())
            break
        elif choice == '3':
            print("\nGoodbye!")
            sys.exit(0)
        else:
            print("[ERROR] Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()