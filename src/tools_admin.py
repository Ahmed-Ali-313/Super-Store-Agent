import json
from sqlalchemy import or_
from src.database import get_session
from src.models import Product

# ============================================
# ADMIN TOOLS - CRUD Operations
# ============================================

# === READ OPERATIONS (Same as customer) ===

def general_search(query: str) -> str:
    """
    Search for products by name or description.
    Admin can use this to find products before updating them.
    """
    session = get_session()
    try:
        search_term = f"%{query}%"
        products = session.query(Product).filter(
            or_(
                Product.name.like(search_term),
                Product.description.like(search_term)
            )
        ).limit(10).all()
        
        if not products:
            return json.dumps({
                "success": True,
                "count": 0,
                "products": [],
                "message": "No products found matching your search"
            })
        
        results = [p.to_dict() for p in products]
        return json.dumps({"success": True, "count": len(results), "products": results})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


def get_product_details(product_id: int) -> str:
    """Get detailed information about a specific product by ID."""
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False, 
                "error": f"Product with ID {product_id} not found"
            })
        
        data = product.to_dict()
        data['in_stock'] = product.stock_quantity > 0
        data['full_location'] = f"Aisle {product.location_aisle}, Shelf {product.location_shelf}, Section {product.location_section}"
        
        return json.dumps({"success": True, "product": data})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


def view_all_products() -> str:
    """
    View all products in inventory with stock levels.
    Useful for admin to get an overview.
    """
    session = get_session()
    try:
        products = session.query(Product).order_by(Product.name).all()
        results = [p.to_dict() for p in products]
        
        # Calculate summary stats
        total_products = len(products)
        out_of_stock = len([p for p in products if p.stock_quantity == 0])
        low_stock = len([p for p in products if 0 < p.stock_quantity <= 4])
        
        return json.dumps({
            "success": True,
            "total_products": total_products,
            "out_of_stock": out_of_stock,
            "low_stock": low_stock,
            "products": results
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


# === WRITE OPERATIONS (Admin only) ===

def update_stock(product_id: int, new_quantity: int) -> str:
    """
    Update the stock quantity of a product.
    
    Args:
        product_id: The ID of the product to update
        new_quantity: The new stock quantity (must be >= 0)
    
    Returns:
        JSON with success status and updated product details
    """
    if new_quantity < 0:
        return json.dumps({
            "success": False,
            "error": "Stock quantity cannot be negative"
        })
    
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False,
                "error": f"Product with ID {product_id} not found"
            })
        
        old_quantity = product.stock_quantity
        product.stock_quantity = new_quantity
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Stock updated successfully for {product.name}",
            "product_id": product_id,
            "product_name": product.name,
            "old_quantity": old_quantity,
            "new_quantity": new_quantity,
            "change": new_quantity - old_quantity
        })
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


def update_price(product_id: int, new_price: float) -> str:
    """
    Update the price of a product.
    
    Args:
        product_id: The ID of the product to update
        new_price: The new price (must be > 0)
    
    Returns:
        JSON with success status and updated product details
    """
    if new_price <= 0:
        return json.dumps({
            "success": False,
            "error": "Price must be greater than 0"
        })
    
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False,
                "error": f"Product with ID {product_id} not found"
            })
        
        old_price = float(product.price)
        product.price = new_price
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Price updated successfully for {product.name}",
            "product_id": product_id,
            "product_name": product.name,
            "old_price": old_price,
            "new_price": new_price,
            "price_change": new_price - old_price
        })
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


def add_product(name: str, brand: str, category: str, price: float, 
                stock_quantity: int, location_aisle: str, location_shelf: str, 
                location_section: str, description: str = "") -> str:
    """
    Add a new product to inventory.
    
    Args:
        name: Product name
        brand: Brand name
        category: Must be 'Grocery', 'Skincare', or 'Electronics'
        price: Product price (must be > 0)
        stock_quantity: Initial stock (must be >= 0)
        location_aisle: Aisle location (e.g., 'A5')
        location_shelf: Shelf location (e.g., 'S3')
        location_section: Section (e.g., 'SEC-A')
        description: Optional product description
    
    Returns:
        JSON with success status and new product details
    """
    # Validation
    valid_categories = ['Grocery', 'Skincare', 'Electronics']
    if category not in valid_categories:
        return json.dumps({
            "success": False,
            "error": f"Category must be one of: {', '.join(valid_categories)}"
        })
    
    if price <= 0:
        return json.dumps({"success": False, "error": "Price must be greater than 0"})
    
    if stock_quantity < 0:
        return json.dumps({"success": False, "error": "Stock quantity cannot be negative"})
    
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


def delete_product(product_id: int) -> str:
    """
    Delete a product from inventory.
    
    Args:
        product_id: The ID of the product to delete
    
    Returns:
        JSON with success status
    """
    session = get_session()
    try:
        product = session.query(Product).filter(
            Product.product_id == product_id
        ).first()
        
        if not product:
            return json.dumps({
                "success": False,
                "error": f"Product with ID {product_id} not found"
            })
        
        product_name = product.name
        session.delete(product)
        session.commit()
        
        return json.dumps({
            "success": True,
            "message": f"Product '{product_name}' (ID: {product_id}) deleted successfully"
        })
    except Exception as e:
        session.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()


def get_low_stock_products(threshold: int = 5) -> str:
    """
    Get all products with stock below threshold.
    
    Args:
        threshold: Stock level threshold (default: 5)
    
    Returns:
        JSON with list of low stock products
    """
    session = get_session()
    try:
        products = session.query(Product).filter(
            Product.stock_quantity < threshold
        ).order_by(Product.stock_quantity.asc()).all()
        
        results = [{
            "product_id": p.product_id,
            "name": p.name,
            "brand": p.brand,
            "category": p.category,
            "stock_quantity": p.stock_quantity,
            "location": f"Aisle {p.location_aisle}, Shelf {p.location_shelf}, Section {p.location_section}"
        } for p in products]
        
        return json.dumps({
            "success": True,
            "threshold": threshold,
            "count": len(results),
            "low_stock_products": results
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()