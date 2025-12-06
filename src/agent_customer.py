import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aioconsole import ainput 

from phi.agent import Agent
from phi.model.openai import OpenAIChat

# We use standard Python functions instead of a custom @function_tool decorator
from src.tools_customer import general_search, category_search, get_product_details, check_availability
from src.config import config
from src.auth import register_user, login_user, get_or_create_session, create_new_session, save_session
from src.database import init_database


# === CONVERSATION SESSION CLASS ===
class ConversationSession:
    """Manages conversation history for a customer session."""
    
    def __init__(self, session_id=None, messages=None):
        self.session_id = session_id
        self.messages = messages if messages else []
        self.exchange_count = len([m for m in self.messages if m["role"] == "assistant"])
    
    def add_user_message(self, content: str):
        """Add customer message to history."""
        self.messages.append({
            "role": "user",
            "content": content
        })
    
    def add_assistant_message(self, content: str):
        """Add assistant response to history."""
        self.messages.append({
            "role": "assistant",
            "content": content
        })
        self.exchange_count += 1
    
    def get_context_string(self):
        """Build context string from conversation history."""
        if not self.messages:
            return ""
        
        context_parts = []
        for msg in self.messages[:-1]:  # Exclude current message
            role = "Customer" if msg["role"] == "user" else "You (Assistant)"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    def get_summary(self):
        """Get session statistics."""
        return {
            "total_messages": len(self.messages),
            "exchanges": self.exchange_count,
            "user_messages": len([m for m in self.messages if m["role"] == "user"]),
            "assistant_messages": len([m for m in self.messages if m["role"] == "assistant"])
        }
    
    def clear(self):
        """Clear conversation history."""
        self.messages = []
        self.exchange_count = 0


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


# === SETUP AGENT ===
agent1 = Agent(
    name="CustomerAssistant",
    model=model,
    instructions=[
        "You are a helpful customer service assistant for a superstore.",
        "Your goal is to help customers find products, prices, and locations.",
        "",
        "IMPORTANT - Memory & Context:",
        "- You can see the full conversation history in the context provided",
        "- Remember what products the customer previously asked about",
        "- When customer says 'it', 'that', 'this product', refer to items from previous messages",
        "- If customer asked about Product A and then asks 'is it available?', understand they mean Product A",
        "- Build naturally on previous conversation - don't repeat information unnecessarily",
        "",
        "Guidelines:",
        "- When giving a location, ALWAYS format it as: 'Aisle X, Shelf Y, Section Z'",
        "- If a product is not found, politely suggest alternatives based on conversation context",
        "- Use 'general_search' for searching by name or keywords",
        "- Use 'category_search' for browsing (Grocery, Skincare, Electronics)",
        "- Use 'check_availability' specifically for stock questions",
        "- Be conversational, polite, and concise",
        "- Reference previous products naturally when relevant"
    ],
    tools=[general_search, category_search, get_product_details, check_availability],
    show_tool_calls=False,  # ← CHANGED: Disabled tool call display
    markdown=False,         # ← CHANGED: Disabled markdown for cleaner output
)


# === MAIN LOOP ===
async def main():
    # Initialize database
    init_database()
    
    print("="*60)
    print("[CUSTOMER] Welcome to Our Superstore Customer Agent [AI]")
    print("="*60)
    
    # === LOGIN/REGISTER ===
    current_user = None
    session = None
    
    while not current_user:
        print("\n[AUTH] Authentication")
        print("1. Login")
        print("2. Register as new customer")
        choice = (await ainput("\nChoose (1 or 2): ")).strip()
        
        if choice == "1":
            email = (await ainput("[EMAIL] Enter your email: ")).strip()
            password = (await ainput("[PASSWORD] Enter your password: ")).strip()
            
            result = login_user(email, password)
            if result["success"]:
                print(f"\n[OK] {result['message']}")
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
                    messages=session_data["conversation_history"]
                )
                if session.messages:
                    print(f"📚 Loaded previous conversation with {len(session.messages)} messages")
            else:
                print(f"\n❌ {result['message']}")
        
        elif choice == "2":
            email = (await ainput("📧 Enter your email: ")).strip()
            password = (await ainput("🔑 Create a password: ")).strip()
            
            result = register_user(email, password, "customer")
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
                    messages=session_data["conversation_history"]
                )
            else:
                print(f"\n❌ {result['message']}")
        else:
            print("Invalid choice. Please try again.")
    
    print(f"\n{'='*60}")
    print(f"👤 Logged in as: {current_user['email']} (Customer)")
    print(f"{'='*60}\n")
    
    try:
        while True:
            try:
                user_input = await ainput("\nYou: ")
                user_input = user_input.strip()
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit']:
                    summary = session.get_summary()
                    print("\n" + "="*60)
                    print("📊 Session Summary:")
                    print(f"   Total exchanges: {summary['exchanges']}")
                    print(f"   Your messages: {summary['user_messages']}")
                    print(f"   Customer Agent messages: {summary['assistant_messages']}")
                    print("="*60)
                    
                    # Save session before exiting
                    save_session(session.session_id, session.messages)
                    print("💾 Session saved successfully!")
                    print("Customer Agent: Thank you for visiting our Superstore! 👋")
                    print("="*60)
                    break
                
                if user_input.lower() == 'history':
                    summary = session.get_summary()
                    print("\n📊 Current Session:")
                    print(f"   Exchanges: {summary['exchanges']}")
                    print(f"   Total messages: {summary['total_messages']}")
                    
                    if session.messages:
                        print("\n📝 Recent Conversation (last 6 messages):")
                        recent = session.messages[-6:]
                        for msg in recent:
                            role = "You" if msg["role"] == "user" else "Customer Agent"
                            content = msg["content"][:80] + "..." if len(msg["content"]) > 80 else msg["content"]
                            print(f"   {role}: {content}")
                    continue
                
                if user_input.lower() == 'clear':
                    session.clear()
                    print("🔄 Conversation memory cleared! Starting fresh.")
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
                        messages=session_data["conversation_history"]
                    )
                    print("✨ Started a new conversation session!")
                    continue
                
                if not user_input:
                    continue
                
                # Add user message to session
                session.add_user_message(user_input)
                
                # Build contextual input with conversation history
                context = session.get_context_string()
                
                if context:
                    # If there's conversation history, include it
                    contextual_input = f"""[Previous conversation context:
{context}]

Current customer question: {user_input}"""
                else:
                    # First message, no context
                    contextual_input = user_input
                
                # Collect assistant response
                assistant_response = ""
                
                print("Customer Agent: ", end="", flush=True)
                
                # Use the async runner with streaming enabled
                async for chunk in await agent1.arun(contextual_input, stream=True):
                    # Only print the actual content, not tool results
                    if getattr(chunk, "content", None):
                        print(chunk.content, end="", flush=True)
                        assistant_response += chunk.content

                print()  # New line after response
                
                # Add assistant response to session history
                if assistant_response:
                    session.add_assistant_message(assistant_response)
                
                # Show session indicator every 5 exchanges
                if session.exchange_count > 0 and session.exchange_count % 5 == 0:
                    print(f"\n💬 [Session: {session.exchange_count} exchanges]")

            except Exception as e:
                # Print full traceback to help debug intermittent errors
                import traceback
                print()
                traceback.print_exc()
                print(f"[System Error]: {str(e)}")
    
    except (KeyboardInterrupt, asyncio.CancelledError):
        # Save session before exiting
        if session and session.session_id:
            save_session(session.session_id, session.messages)
        print("\n" + "="*60)
        print("Thank you for visiting our Superstore! 👋")
        print("="*60)

if __name__ == "__main__":
    asyncio.run(main())