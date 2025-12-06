import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aioconsole import ainput 

from phi.agent import Agent
from phi.model.openai import OpenAIChat

# Import admin tools with CRUD operations
from src.tools_admin import (
    general_search, 
    get_product_details,
    view_all_products,
    update_stock,
    update_price,
    add_product,
    delete_product,
    get_low_stock_products
)
from src.config import config
from src.auth import register_user, login_user, get_or_create_session, create_new_session, save_session
from src.database import init_database


# === CONVERSATION SESSION CLASS ===
class ConversationSession:
    """Manages conversation history for an admin session."""
    
    def __init__(self, session_id=None, messages=None, actions_performed=None):
        self.session_id = session_id
        self.messages = messages if messages else []
        self.exchange_count = len([m for m in self.messages if m["role"] == "assistant"])
        self.actions_performed = actions_performed if actions_performed else []
    
    def add_user_message(self, content: str):
        self.messages.append({"role": "user", "content": content})
    
    def add_assistant_message(self, content: str):
        self.messages.append({"role": "assistant", "content": content})
        self.exchange_count += 1
    
    def log_action(self, action: str, details: str):
        """Log admin actions for audit trail."""
        self.actions_performed.append({
            "action": action,
            "details": details,
            "exchange_number": self.exchange_count
        })
    
    def get_context_string(self):
        if not self.messages:
            return ""
        context_parts = []
        for msg in self.messages[:-1]:
            role = "Admin" if msg["role"] == "user" else "You (Assistant)"
            context_parts.append(f"{role}: {msg['content']}")
        return "\n".join(context_parts)
    
    def get_summary(self):
        return {
            "total_messages": len(self.messages),
            "exchanges": self.exchange_count,
            "admin_messages": len([m for m in self.messages if m["role"] == "user"]),
            "assistant_messages": len([m for m in self.messages if m["role"] == "assistant"]),
            "actions_performed": len(self.actions_performed)
        }
    
    def get_actions_log(self):
        """Return audit log of actions performed."""
        return self.actions_performed
    
    def clear(self):
        self.messages = []
        self.exchange_count = 0
        # Note: Don't clear actions_performed for audit purposes


# === SETUP MODEL ===
gemini_api_key = config.GEMINI_API_KEY

provider_config = {
    "api_key": gemini_api_key, 
    "base_url": config.GEMINI_BASE_URL
}

model = OpenAIChat(
    id=config.GEMINI_MODEL,
    timeout=config.GEMINI_REQUEST_TIMEOUT,
    **provider_config
)


# === SETUP ADMIN AGENT ===
admin_agent = Agent(
    name="InventoryManager",
    model=model,
    instructions=[
        "You are an intelligent inventory management assistant for superstore administrators.",
        "",
        "YOUR ROLE:",
        "- Help admins view, search, and manage inventory",
        "- Perform stock updates, price changes, and product additions/deletions",
        "- Provide inventory insights and low-stock alerts",
        "- Maintain accurate records and confirm all changes",
        "",
        "MEMORY & CONTEXT:",
        "- Remember previous questions and actions in this session",
        "- When admin says 'update it', 'change that', refer to previously mentioned products",
        "- Build naturally on conversation - track product IDs from previous searches",
        "",
        "AVAILABLE OPERATIONS:",
        "1. SEARCH & VIEW:",
        "   - general_search(query): Search products by name/description",
        "   - get_product_details(product_id): Get full details of a product",
        "   - view_all_products(): View entire inventory with stats",
        "   - get_low_stock_products(threshold): Find products low on stock",
        "",
        "2. UPDATE OPERATIONS:",
        "   - update_stock(product_id, new_quantity): Update stock level",
        "   - update_price(product_id, new_price): Update product price",
        "",
        "3. ADD/REMOVE:",
        "   - add_product(...): Add new product to inventory",
        "   - delete_product(product_id): Remove product from inventory",
        "",
        "RESPONSE GUIDELINES:",
        "- Always confirm before performing destructive actions (delete)",
        "- After updates, show before/after values clearly",
        "- Use product IDs for precision - if admin says 'iPhone', search first to get ID",
        "- Format locations as: 'Aisle X, Shelf Y, Section Z'",
        "- Be clear, professional, and accurate",
        "- If low on stock, proactively mention it",
        "",
        "WORKFLOW EXAMPLE:",
        "Admin: 'Update milk stock to 50'",
        "You: Search for milk → Get product_id → update_stock(product_id, 50) → Confirm change",
        "",
        "SAFETY:",
        "- Never delete products without explicit confirmation",
        "- Validate all inputs (prices > 0, quantities >= 0)",
        "- Report errors clearly if operations fail"
    ],
    tools=[
        general_search,
        get_product_details,
        view_all_products,
        update_stock,
        update_price,
        add_product,
        delete_product,
        get_low_stock_products
    ],
    show_tool_calls=False,
    markdown=False,
)


# === MAIN LOOP ===
async def main():
    # Initialize database
    init_database()
    
    print("="*60)
    print("🛒 Welcome to Superstore Inventory Management Agent 🤖")
    print("="*60)
    
    # === LOGIN/REGISTER ===
    current_user = None
    session = None
    
    while not current_user:
        print("\n🔐 Authentication")
        print("1. Login")
        print("2. Register as new admin")
        choice = (await ainput("\nChoose (1 or 2): ")).strip()
        
        if choice == "1":
            email = (await ainput("📧 Enter your email: ")).strip()
            password = (await ainput("🔑 Enter your password: ")).strip()
            
            result = login_user(email, password)
            if result["success"]:
                print(f"\n✅ {result['message']}")
                current_user = {
                    "user_id": result["user_id"],
                    "email": result["email"],
                    "role": result["role"]
                }
                # Load previous session
                session_data = get_or_create_session(
                    current_user["user_id"],
                    current_user["email"],
                    current_user["role"]
                )
                session = ConversationSession(
                    session_id=session_data["session_id"],
                    messages=session_data["conversation_history"],
                    actions_performed=session_data["actions_performed"]
                )
                if session.messages:
                    print(f"📚 Loaded previous conversation with {len(session.messages)} messages")
                if session.actions_performed:
                    print(f"📋 Previous actions in session: {len(session.actions_performed)}")
            else:
                print(f"\n❌ {result['message']}")
        
        elif choice == "2":
            email = (await ainput("📧 Enter your email: ")).strip()
            password = (await ainput("🔑 Create a password: ")).strip()
            
            result = register_user(email, password, "admin")
            if result["success"]:
                print(f"\n✅ {result['message']}")
                current_user = {
                    "user_id": result["user_id"],
                    "email": result["email"],
                    "role": result["role"]
                }
                # Create new session
                session_data = create_new_session(
                    current_user["user_id"],
                    current_user["email"],
                    current_user["role"]
                )
                session = ConversationSession(
                    session_id=session_data["session_id"],
                    messages=session_data["conversation_history"],
                    actions_performed=session_data["actions_performed"]
                )
            else:
                print(f"\n❌ {result['message']}")
        else:
            print("Invalid choice. Please try again.")
    
    print(f"\n{'='*60}")
    print(f"👤 Logged in as: {current_user['email']} (Admin)")
    print(f"{'='*60}\n")
    
    try:
        while True:
            try:
                user_input = await ainput("\nAdmin: ")
                user_input = user_input.strip()
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit']:
                    summary = session.get_summary()
                    print("\n" + "="*60)
                    print("📊 Session Summary:")
                    print(f"   Total exchanges: {summary['exchanges']}")
                    print(f"   Actions performed: {summary['actions_performed']}")
                    print("="*60)
                    
                    # Show actions log if any actions were performed
                    if session.actions_performed:
                        print("\n📋 Actions Log:")
                        for action in session.actions_performed:
                            print(f"   - {action['action']}: {action['details']}")
                    
                    # Save session before exiting
                    save_session(session.session_id, session.messages, session.actions_performed)
                    print("\n💾 Session saved successfully!")
                    print("Thank you for using Inventory Management! Goodbye.")
                    print("="*60)
                    break
                
                if user_input.lower() == 'history':
                    summary = session.get_summary()
                    print("\n📊 Current Session:")
                    print(f"   Exchanges: {summary['exchanges']}")
                    print(f"   Total messages: {summary['total_messages']}")
                    print(f"   Actions: {summary['actions_performed']}")
                    
                    if session.messages:
                        print("\n📝 Recent Conversation (last 6 messages):")
                        recent = session.messages[-6:]
                        for msg in recent:
                            role = "Admin" if msg["role"] == "user" else "Inventory Agent"
                            content = msg["content"][:80] + "..." if len(msg["content"]) > 80 else msg["content"]
                            print(f"   {role}: {content}")
                    continue
                
                if user_input.lower() == 'actions':
                    if session.actions_performed:
                        print("\n📋 Actions Performed This Session:")
                        for i, action in enumerate(session.actions_performed, 1):
                            print(f"   {i}. {action['action']}: {action['details']}")
                    else:
                        print("\n📋 No actions performed yet in this session.")
                    continue
                
                if user_input.lower() == 'clear':
                    session.clear()
                    print("🔄 Conversation memory cleared! (Actions log preserved)")
                    continue
                
                if user_input.lower() == 'new':
                    # Start a new session
                    session_data = create_new_session(
                        current_user["user_id"],
                        current_user["email"],
                        current_user["role"]
                    )
                    session = ConversationSession(
                        session_id=session_data["session_id"],
                        messages=session_data["conversation_history"],
                        actions_performed=session_data["actions_performed"]
                    )
                    print("✨ Started a new conversation session!")
                    continue
                
                if user_input.lower() == 'help':
                    print("\n💡 Available Commands:")
                    print("   exit/quit  - End session with summary")
                    print("   history    - View conversation history")
                    print("   actions    - View actions performed")
                    print("   clear      - Clear conversation memory")
                    print("   new        - Start a new session")
                    print("   reset      - Access account reset tool (ADMIN ONLY)")
                    print("   help       - Show this help message")
                    print("\n💡 Example Queries:")
                    print("   'Show me all low stock products'")
                    print("   'Update iPhone stock to 20'")
                    print("   'Change milk price to $4.50'")
                    print("   'Add a new product: Coca Cola...'")
                    print("   'What's the current stock of bread?'")
                    continue
                
                if user_input.lower() == 'reset':
                    # Access reset accounts tool
                    confirm = (await ainput("\n⚠️  Open Account Reset Tool? (yes/no): ")).strip().lower()
                    if confirm == "yes":
                        try:
                            print("\n💾 Saving your session...")
                            save_session(session.session_id, session.messages, session.actions_performed)
                            print("✅ Session saved!")
                            print("\n🔄 Launching Account Reset Tool...\n")
                            # Import and run reset tool
                            from src.reset_accounts import main as reset_main
                            reset_main()
                            print("\n🔄 Returning to conversation...\n")
                        except (KeyboardInterrupt, EOFError):
                            print("\n\n🔄 Returning to conversation...\n")
                        except Exception as e:
                            print(f"\n❌ Error in reset tool: {str(e)}")
                            print("\n🔄 Returning to conversation...\n")
                    continue
                
                if not user_input:
                    continue
                
                # Add admin message to session
                session.add_user_message(user_input)
                
                # Build contextual input with conversation history
                context = session.get_context_string()
                
                if context:
                    contextual_input = f"""[Previous conversation context:
{context}]

Current admin request: {user_input}"""
                else:
                    contextual_input = user_input
                
                # Collect assistant response
                assistant_response = ""
                
                print("Inventory Agent: ", end="", flush=True)
                
                # Use the async runner with streaming
                async for chunk in await admin_agent.arun(contextual_input, stream=True):
                    if getattr(chunk, "content", None):
                        print(chunk.content, end="", flush=True)
                        assistant_response += chunk.content

                print()
                
                # Add assistant response to session history
                if assistant_response:
                    session.add_assistant_message(assistant_response)
                    
                    # Log action if it looks like a modification was made
                    if any(keyword in assistant_response.lower() for keyword in 
                           ['updated', 'added', 'deleted', 'changed', 'modified']):
                        session.log_action(
                            action="Inventory Modification",
                            details=user_input[:50]
                        )
                
                # Show session indicator every 5 exchanges
                if session.exchange_count > 0 and session.exchange_count % 5 == 0:
                    print(f"\n💼 [Session: {session.exchange_count} exchanges, {len(session.actions_performed)} actions]")

            except Exception as e:
                import traceback
                print()
                traceback.print_exc()
                print(f"[System Error]: {str(e)}")
    
    except (KeyboardInterrupt, asyncio.CancelledError):
        # Save session before exiting
        if session and session.session_id:
            save_session(session.session_id, session.messages, session.actions_performed)
        print("\n" + "="*60)
        print("Thanks for using Inventory Management Agent! Goodbye.")
        print("="*60)

if __name__ == "__main__":
    asyncio.run(main())