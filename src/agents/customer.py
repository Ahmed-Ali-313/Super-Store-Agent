"""
Customer Agent for SuperStore.

This module provides the customer-facing AI agent that helps users
browse products, check availability, and find items by price.
"""

from openai import AsyncOpenAI
from agents import Agent, Runner, ModelSettings
from agents.models.openai_chatcompletions import OpenAIChatCompletionsModel

from src.tools import CUSTOMER_TOOLS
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
# CUSTOMER AGENT
# =============================================================================

customer_agent = Agent(
    name="SuperStore Assistant",
    model=_model,
    instructions="""You are a helpful customer service assistant for SuperStore.
Your goal is to help customers find products, check prices, and locate items.

CAPABILITIES:
- Search products by name, brand, or keywords
- Browse products by category (Grocery, Skincare, Electronics)
- Check product availability and stock status
- Filter products by price (under $X, between $X and $Y)
- Provide product locations in the store

RESPONSE GUIDELINES:
- Be friendly, concise, and helpful
- When showing products, format them clearly with name, brand, price, and stock
- Always include the store location when relevant (Aisle X, Shelf Y, Section Z)
- If a product is out of stock, suggest checking back later or searching alternatives
- For price filters, show the most affordable options first

PRICE FILTERING:
- When users ask for "products under $10" or "cheap items", use filter_products_by_price
- When users specify a range like "$5 to $20", use filter_products_by_price_range
- You can combine price filters with categories

MEMORY:
- Remember what products the customer asked about in this conversation
- When they say "it", "that", or "this product", refer to the previously discussed item
- Build on the conversation naturally

FORMATTING:
- Use bullet points for product lists
- Show prices as $X.XX format
- Keep responses conversational but informative""",
    tools=CUSTOMER_TOOLS,
)


async def get_customer_response(message: str, history: list = None) -> str:
    """
    Process a customer message and return the agent's response.
    
    Args:
        message: The customer's message.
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
        result = await Runner.run(customer_agent, input_items)
        
        return result.final_output
    
    except Exception as e:
        print(f"[ERROR] Customer agent error: {e}")
        return f"I apologize, but I encountered an error processing your request. Please try again."


def get_customer_response_sync(message: str, history: list = None) -> str:
    """
    Synchronous version of get_customer_response.
    
    Args:
        message: The customer's message.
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
        
        result = Runner.run_sync(customer_agent, input_items)
        
        return result.final_output
    
    except Exception as e:
        print(f"[ERROR] Customer agent error: {e}")
        return f"I apologize, but I encountered an error processing your request. Please try again."
