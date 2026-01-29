"""
Tools for SuperStore AI Agent.

This module provides function tools for both customer and admin agents
to interact with the product database.
"""

import json
from typing import Optional
from sqlalchemy import or_, and_, func
from agents import function_tool

from src.database import get_session
from src.models import Product


# =============================================================================
# SEARCH TOOLS (Available to both Customer and Admin)
# =============================================================================

@function_tool
def search_products(query: str) -> str:
    """
    Search products by name, brand, or description.
    
    Use this tool when a user wants to find products by keywords.
    Handles multi-word queries and special characters like apostrophes.
    
    Args:
        query: Search keywords (e.g., "milk", "olpers", "cooking oil").
    
    Returns:
        JSON with matching products including id, name, brand, price, and stock.
    """
    session = get_session()
    try:
        words = query.split()
        conditions = []
        
        for word in words:
            search_term = f"%{word}%"
            conditions.extend([
                Product.name.ilike(search_term),
                Product.brand.ilike(search_term),
                Product.description.ilike(search_term),
                func.replace(Product.name, "'", "").ilike(search_term),
                func.replace(Product.brand, "'", "").ilike(search_term),
            ])
        
        products = session.query(Product).filter(or_(*conditions)).limit(20).all()
        
        # Remove duplicates
        seen = set()
        unique = []
        for p in products:
            if p.product_id not in seen:
                seen.add(p.product_id)
                unique.append(p)
        
        results = [p.to_dict() for p in unique]
        return json.dumps({"success": True, "count": len(results), "products": results})
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def get_products_by_category(category: str) -> str:
    """
    Get all products in a specific category.
    
    Use this tool when a user wants to browse products by category.
    
    Args:
        category: Category name - must be "Grocery", "Skincare", or "Electronics".
    
    Returns:
        JSON with all products in the category sorted by name.
    """
    session = get_session()
    try:
        valid_categories = ["Grocery", "Skincare", "Electronics"]
        formatted = category.capitalize()
        
        if formatted not in valid_categories:
            return json.dumps({
                "success": False, 
                "error": f"Invalid category. Must be: {', '.join(valid_categories)}"
            })
        
        products = session.query(Product).filter(
            Product.category == formatted
        ).order_by(Product.name.asc()).all()
        
        results = [p.to_dict() for p in products]
        return json.dumps({"success": True, "count": len(results), "products": results})
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def get_product_details(product_id: int) -> str:
    """
    Get detailed information about a specific product.
    
    Use this tool to get full details including location, stock, and description.
    
    Args:
        product_id: The numeric ID of the product.
    
    Returns:
        JSON with complete product details including location and availability.
    """
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False, 
                "error": f"Product ID {product_id} not found"
            })
        
        data = product.to_dict()
        stock = product.stock_quantity or 0
        data["in_stock"] = stock > 0
        data["stock_status"] = "in_stock" if stock > 4 else ("low_stock" if stock > 0 else "out_of_stock")
        data["full_location"] = f"Aisle {product.location_aisle}, Shelf {product.location_shelf}, Section {product.location_section}"
        
        return json.dumps({"success": True, "product": data})
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def check_availability(product_name: str) -> str:
    """
    Check if a product is in stock.
    
    Use this tool when a user asks about product availability or stock status.
    
    Args:
        product_name: Product name or brand to check.
    
    Returns:
        JSON with stock status (in_stock, low_stock, or out_of_stock) and quantity.
    """
    session = get_session()
    try:
        words = product_name.split()
        conditions = []
        
        for word in words:
            search_term = f"%{word}%"
            conditions.extend([
                Product.name.ilike(search_term),
                Product.brand.ilike(search_term),
                func.replace(Product.name, "'", "").ilike(search_term),
                func.replace(Product.brand, "'", "").ilike(search_term),
            ])
        
        products = session.query(Product).filter(or_(*conditions)).limit(10).all()
        
        if not products:
            return json.dumps({"success": False, "error": "Product not found"})
        
        # Remove duplicates
        seen = set()
        unique = []
        for p in products:
            if p.product_id not in seen:
                seen.add(p.product_id)
                unique.append(p)
        
        results = []
        for product in unique:
            qty = product.stock_quantity or 0
            
            if qty <= 0:
                status, msg = "out_of_stock", "Currently out of stock."
            elif qty <= 4:
                status, msg = "low_stock", f"Low stock! Only {qty} units remaining."
            else:
                status, msg = "in_stock", f"In stock ({qty} units)."
            
            results.append({
                "product_id": product.product_id,
                "name": product.name,
                "brand": product.brand,
                "status": status,
                "message": msg,
                "quantity": qty
            })
        
        return json.dumps({"success": True, "count": len(results), "products": results})
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def filter_products_by_price(max_price: float, category: Optional[str] = None) -> str:
    """
    Find products under a specific price.
    
    Use this tool when a user wants to find affordable products or filter by budget.
    Examples: "products under $10", "grocery items less than $5", "cheap electronics".
    
    Args:
        max_price: Maximum price in dollars (e.g., 10.0 for products under $10).
        category: Optional category filter - "Grocery", "Skincare", or "Electronics".
    
    Returns:
        JSON with products priced at or below the specified amount.
    """
    session = get_session()
    try:
        query = session.query(Product).filter(Product.price <= max_price)
        
        if category:
            formatted = category.capitalize()
            valid_categories = ["Grocery", "Skincare", "Electronics"]
            if formatted in valid_categories:
                query = query.filter(Product.category == formatted)
        
        products = query.order_by(Product.price.asc()).limit(30).all()
        
        if not products:
            msg = f"No products found under ${max_price}"
            if category:
                msg += f" in {category}"
            return json.dumps({"success": True, "count": 0, "products": [], "message": msg})
        
        results = [p.to_dict() for p in products]
        return json.dumps({
            "success": True, 
            "count": len(results), 
            "max_price": max_price,
            "products": results
        })
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def filter_products_by_price_range(min_price: float, max_price: float, category: Optional[str] = None) -> str:
    """
    Find products within a price range.
    
    Use this tool when a user specifies both minimum and maximum price.
    Examples: "products between $5 and $20", "items from $10 to $50".
    
    Args:
        min_price: Minimum price in dollars.
        max_price: Maximum price in dollars.
        category: Optional category filter - "Grocery", "Skincare", or "Electronics".
    
    Returns:
        JSON with products within the specified price range.
    """
    session = get_session()
    try:
        query = session.query(Product).filter(
            and_(Product.price >= min_price, Product.price <= max_price)
        )
        
        if category:
            formatted = category.capitalize()
            valid_categories = ["Grocery", "Skincare", "Electronics"]
            if formatted in valid_categories:
                query = query.filter(Product.category == formatted)
        
        products = query.order_by(Product.price.asc()).limit(30).all()
        
        if not products:
            msg = f"No products found between ${min_price} and ${max_price}"
            if category:
                msg += f" in {category}"
            return json.dumps({"success": True, "count": 0, "products": [], "message": msg})
        
        results = [p.to_dict() for p in products]
        return json.dumps({
            "success": True, 
            "count": len(results),
            "price_range": {"min": min_price, "max": max_price},
            "products": results
        })
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


# =============================================================================
# ADMIN-ONLY TOOLS (Inventory Management)
# =============================================================================

@function_tool
def view_all_products() -> str:
    """
    View complete inventory with statistics.
    
    Admin tool to get an overview of all products and stock levels.
    
    Returns:
        JSON with all products and summary stats (total, out_of_stock, low_stock).
    """
    session = get_session()
    try:
        products = session.query(Product).order_by(Product.name).all()
        results = [p.to_dict() for p in products]
        
        total = len(products)
        out_of_stock = len([p for p in products if (p.stock_quantity or 0) == 0])
        low_stock = len([p for p in products if 0 < (p.stock_quantity or 0) <= 4])
        
        return json.dumps({
            "success": True,
            "total_products": total,
            "out_of_stock": out_of_stock,
            "low_stock": low_stock,
            "products": results
        })
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def get_low_stock_products(threshold: int = 5) -> str:
    """
    Find products with low stock levels.
    
    Admin tool to identify products that need restocking.
    
    Args:
        threshold: Stock level threshold (default: 5). Products below this are returned.
    
    Returns:
        JSON with products having stock below the threshold.
    """
    session = get_session()
    try:
        products = session.query(Product).filter(
            Product.stock_quantity.isnot(None),
            Product.stock_quantity < threshold
        ).order_by(Product.stock_quantity.asc()).all()
        
        results = [{
            "product_id": p.product_id,
            "name": p.name,
            "brand": p.brand,
            "category": p.category,
            "stock_quantity": p.stock_quantity,
            "location": f"Aisle {p.location_aisle}, Shelf {p.location_shelf}"
        } for p in products]
        
        return json.dumps({
            "success": True,
            "threshold": threshold,
            "count": len(results),
            "products": results
        })
    
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def update_stock(product_id: int, new_quantity: int) -> str:
    """
    Update product stock quantity.
    
    Admin tool to modify inventory levels.
    
    Args:
        product_id: The ID of the product to update.
        new_quantity: New stock quantity (must be >= 0).
    
    Returns:
        JSON with update confirmation and old/new quantities.
    """
    if new_quantity < 0:
        return json.dumps({"success": False, "error": "Stock cannot be negative"})
    
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False, 
                "error": f"Product ID {product_id} not found"
            })
        
        old_qty = product.stock_quantity
        product.stock_quantity = new_quantity
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Stock updated for {product.name}",
            "product_id": product_id,
            "product_name": product.name,
            "old_quantity": old_qty,
            "new_quantity": new_quantity
        })
    
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def update_price(product_id: int, new_price: float) -> str:
    """
    Update product price.
    
    Admin tool to modify product pricing.
    
    Args:
        product_id: The ID of the product to update.
        new_price: New price in dollars (must be > 0).
    
    Returns:
        JSON with update confirmation and old/new prices.
    """
    if new_price <= 0:
        return json.dumps({"success": False, "error": "Price must be greater than 0"})
    
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False, 
                "error": f"Product ID {product_id} not found"
            })
        
        old_price = float(product.price)
        product.price = new_price
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Price updated for {product.name}",
            "product_id": product_id,
            "product_name": product.name,
            "old_price": old_price,
            "new_price": new_price
        })
    
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def add_product(
    name: str,
    brand: str,
    category: str,
    price: float,
    stock_quantity: int,
    location_aisle: str,
    location_shelf: str,
    location_section: str,
    description: str = ""
) -> str:
    """
    Add a new product to inventory.
    
    Admin tool to create new product entries.
    
    Args:
        name: Product name.
        brand: Brand name.
        category: Must be "Grocery", "Skincare", or "Electronics".
        price: Product price (must be > 0).
        stock_quantity: Initial stock (must be >= 0).
        location_aisle: Aisle location (e.g., "A5").
        location_shelf: Shelf location (e.g., "S3").
        location_section: Section (e.g., "SEC-A").
        description: Optional product description.
    
    Returns:
        JSON with the newly created product details.
    """
    valid_categories = ["Grocery", "Skincare", "Electronics"]
    if category not in valid_categories:
        return json.dumps({
            "success": False,
            "error": f"Category must be: {', '.join(valid_categories)}"
        })
    
    if price <= 0:
        return json.dumps({"success": False, "error": "Price must be > 0"})
    
    if stock_quantity < 0:
        return json.dumps({"success": False, "error": "Stock cannot be negative"})
    
    session = get_session()
    try:
        new_product = Product(
            name=name,
            brand=brand,
            category=category,
            price=price,
            stock_quantity=stock_quantity,
            location_aisle=location_aisle,
            location_shelf=location_shelf,
            location_section=location_section,
            description=description
        )
        
        session.add(new_product)
        session.commit()
        session.refresh(new_product)
        
        return json.dumps({
            "success": True,
            "message": f"Product '{name}' added successfully",
            "product": new_product.to_dict()
        })
    
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


@function_tool
def delete_product(product_id: int) -> str:
    """
    Delete a product from inventory.
    
    Admin tool to remove products from the database.
    
    Args:
        product_id: The ID of the product to delete.
    
    Returns:
        JSON with deletion confirmation.
    """
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False, 
                "error": f"Product ID {product_id} not found"
            })
        
        name = product.name
        session.delete(product)
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Product '{name}' (ID: {product_id}) deleted"
        })
    
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


# =============================================================================
# TOOL COLLECTIONS
# =============================================================================

# Tools available to customer agents (read-only)
CUSTOMER_TOOLS = [
    search_products,
    get_products_by_category,
    get_product_details,
    check_availability,
    filter_products_by_price,
    filter_products_by_price_range,
]

# Tools available to admin agents (full CRUD)
ADMIN_TOOLS = [
    search_products,
    get_products_by_category,
    get_product_details,
    check_availability,
    filter_products_by_price,
    filter_products_by_price_range,
    view_all_products,
    get_low_stock_products,
    update_stock,
    update_price,
    add_product,
    delete_product,
]
