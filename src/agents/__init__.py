"""
SuperStore AI Agents.

This package contains the customer and admin agents built with OpenAI Agents SDK.
"""

from src.agents.customer import customer_agent, get_customer_response, get_customer_response_sync
from src.agents.admin import admin_agent, get_admin_response, get_admin_response_sync

__all__ = [
    "customer_agent",
    "get_customer_response",
    "get_customer_response_sync",
    "admin_agent",
    "get_admin_response",
    "get_admin_response_sync",
]
