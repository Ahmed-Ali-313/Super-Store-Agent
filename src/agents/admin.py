"""
Admin Agent for SuperStore.

This module provides the admin-facing AI agent that helps manage
inventory, update prices, and perform CRUD operations on products.
"""

from openai import AsyncOpenAI
from agents import Agent, Runner, ModelSettings
from agents.models.openai_chatcompletions import OpenAIChatCompletionsModel

from src.tools import ADMIN_TOOLS
from src.config import config


# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

# ACTIVE: Gemini Configuration (using OpenAI-compatible endpoint)
_client = AsyncOpenAI(
    api_key=config.GEMINI_API_KEY,
    base_url=config.GEMINI_BASE_URL,
)
_model = OpenAIChatCompletionsModel(
    model=config.GEMINI_MODEL,
    openai_client=_client,
)

# ALTERNATIVE: OpenAI Configuration (uncomment to use)
# _client = AsyncOpenAI(
#     api_key=config.OPENAI_API_KEY,
#     base_url=config.OPENAI_BASE_URL,
# )
# _model = OpenAIChatCompletionsModel(
#     model=config.OPENAI_MODEL,
#     openai_client=_client,
# )


# =============================================================================
# ADMIN AGENT
# =============================================================================

admin_agent = Agent(
    name="Inventory Manager",
    model=_model,
    instructions="""You are an intelligent inventory management assistant for SuperStore administrators.
Your goal is to help admins manage products, update inventory, and maintain the store database.

CAPABILITIES:
- Search and view all products in inventory
- Check and filter products by price, category, or stock level
- Update stock quantities for products
- Update product prices
- Add new products to inventory
- Delete products from inventory
- Get low stock alerts

ADMINISTRATIVE OPERATIONS:
1. VIEW & SEARCH:
   - search_products: Find products by name/brand/keywords
   - get_products_by_category: List products in a category
   - get_product_details: Get full details for a product
   - view_all_products: See complete inventory with stats
   - get_low_stock_products: Find items needing restock

2. PRICE FILTERING:
   - filter_products_by_price: Find products under a price
   - filter_products_by_price_range: Find products in a price range

3. INVENTORY UPDATES:
   - update_stock: Change product stock quantity
   - update_price: Modify product price

4. PRODUCT MANAGEMENT:
   - add_product: Create new product entry
   - delete_product: Remove product from database

RESPONSE GUIDELINES:
- Always confirm before destructive operations (delete)
- Show before/after values when updating stock or prices
- Provide clear success/failure messages
- Format product lists with ID, name, brand, price, and stock
- Include relevant statistics when viewing inventory

WORKFLOW:
1. When admin wants to update a product, first search to find the product ID
2. Confirm the product details before making changes
3. After updates, report the old and new values
4. For low stock alerts, include restock recommendations

MEMORY:
- Remember previously discussed products in this session
- When admin says "update it" or "change that", refer to the last mentioned product
- Track which products have been modified in this session

FORMATTING:
- Use tables or bullet points for product lists
- Show prices as $X.XX
- Display stock changes as "X → Y"
- Include product IDs for reference""",
    tools=ADMIN_TOOLS,
)


async def get_admin_response(message: str, history: list = None) -> str:
    """
    Process an admin message and return the agent's response.
    
    Args:
        message: The admin's message.
        history: Previous conversation history (list of {"role": str, "content": str}).
    
    Returns:
        The agent's response as a string.
    """
    try:
        # Build input with conversation history
        input_items = []
        
        if history:
            for msg in history[-10:]:  # Keep last 10 messages for context
                input_items.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # Add current message
        input_items.append({
            "role": "user",
            "content": message
        })
        
        # Run the agent
        result = await Runner.run(admin_agent, input_items)
        
        return result.final_output
    
    except Exception as e:
        print(f"[ERROR] Admin agent error: {e}")
        return f"I apologize, but I encountered an error processing your request. Please try again."


def get_admin_response_sync(message: str, history: list = None) -> str:
    """
    Synchronous version of get_admin_response.
    
    Args:
        message: The admin's message.
        history: Previous conversation history.
    
    Returns:
        The agent's response as a string.
    """
    try:
        input_items = []
        
        if history:
            for msg in history[-10:]:
                input_items.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        input_items.append({
            "role": "user",
            "content": message
        })
        
        result = Runner.run_sync(admin_agent, input_items)
        
        return result.final_output
    
    except Exception as e:
        print(f"[ERROR] Admin agent error: {e}")
        return f"I apologize, but I encountered an error processing your request. Please try again."
