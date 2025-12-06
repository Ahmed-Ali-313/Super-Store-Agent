import json
from sqlalchemy import or_
from src.database import get_session
from src.models import Product

def general_search(query: str) -> str:
    """
    Searches products by name or description using SQL LIKE with wildcards.
    
    Args:
        query (str): The search term (e.g. "apple", "phone").
        
    Returns:
        str: JSON string containing product results.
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
        
        results = [p.to_dict() for p in products]
        return json.dumps({"success": True, "count": len(results), "products": results})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()

def category_search(category: str) -> str:
    """
    Retrieves all products in a specified category.
    
    Args:
        category (str): Must be 'Grocery', 'Skincare', or 'Electronics'.
        
    Returns:
        str: JSON string containing sorted products.
    """
    session = get_session()
    try:
        # Validate category
        valid_cats = ["Grocery", "Skincare", "Electronics"]
        # Normalize to Title Case to match DB
        formatted_cat = category.capitalize()
        
        if formatted_cat not in valid_cats:
             # Try to find loose match or return error
             if category.lower() == "grocery": formatted_cat = "Grocery"
             elif category.lower() == "skincare": formatted_cat = "Skincare"
             elif category.lower() == "electronics": formatted_cat = "Electronics"
             else:
                return json.dumps({"success": False, "error": f"Invalid category. Must be one of: {valid_cats}"})

        products = session.query(Product).filter(
            Product.category == formatted_cat
        ).order_by(Product.name.asc()).all()
        
        results = [p.to_dict() for p in products]
        return json.dumps({"success": True, "count": len(results), "products": results})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()

def get_product_details(product_id: int) -> str:
    """
    Fetches complete details for a specific product by ID.
    """
    session = get_session()
    try:
        product = session.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return json.dumps({"success": False, "error": "Product not found"})
        
        data = product.to_dict()
        # Ensure `in_stock` is computed safely even if stock_quantity is None or malformed
        try:
            stock_qty = 0 if product.stock_quantity is None else int(product.stock_quantity)
        except (TypeError, ValueError):
            stock_qty = 0
        data['in_stock'] = stock_qty > 0
        data['full_location'] = f"Aisle {product.location_aisle}, Shelf {product.location_shelf}, Section {product.location_section}"
        
        return json.dumps({"success": True, "product": data})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()

def check_availability(product_name: str) -> str:
    """
    Checks stock status returning availability info.
    """
    session = get_session()
    try:
        # Search for the product
        product = session.query(Product).filter(Product.name.like(f"%{product_name}%")).first()
        
        if not product:
            return json.dumps({"success": False, "error": "Product not found"})
        
        # Ensure qty is a safe integer. If database returns None or a non-int,
        # coerce to 0 to avoid TypeError when comparing.
        try:
            if product.stock_quantity is None:
                qty = 0
            else:
                qty = int(product.stock_quantity)
        except (TypeError, ValueError):
            qty = 0

        # Determine status (use safe integer comparisons)
        if qty <= 0:
            status = "out_of_stock"
            msg = "Currently out of stock."
        elif 1 <= qty <= 4:
            status = "low_stock"
            msg = f"Low stock! Only {qty} units remaining."
        else:
            status = "in_stock"
            msg = f"In stock ({qty} units)."
            
        return json.dumps({
            "success": True,
            "product_name": product.name,
            "stock_status": status,
            "message": msg,
            "quantity": qty
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        session.close()