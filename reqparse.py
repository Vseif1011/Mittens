from flask_restful import reqparse
import re

# ---------------- USER ----------------
user_args = reqparse.RequestParser()
user_args.add_argument('name', type=str, required=True, help="Name cannot be blank")
user_args.add_argument('email', type=str, required=True, help="Email cannot be blank")
user_args.add_argument('password', type=str, required=True, help="Password cannot be blank")
user_args.add_argument('phone_number', type=str)
user_args.add_argument('address', type=str)




profile_update_args = reqparse.RequestParser()
profile_update_args.add_argument("name", type=str)
profile_update_args.add_argument("phone_number", type=str)
profile_update_args.add_argument("address", type=str)
profile_update_args.add_argument("gender", type=str)
# ---------------- PRODUCT ----------------
def validate_hex_colors(value):
    """Validate that colors are in hex format (#RRGGBB) and comma-separated"""
    if not value:
        return value
    
    # Split by comma and validate each color
    colors = [color.strip() for color in value.split(',')]
    hex_pattern = re.compile(r'^#[0-9A-Fa-f]{6}$')
    
    for color in colors:
        if not hex_pattern.match(color):
            raise ValueError(f"Invalid hex color format: {color}. Expected format: #RRGGBB (e.g., #FF0000)")
    
    return value

product_args = reqparse.RequestParser()
product_args.add_argument('name', type=str, required=True, help="Product name cannot be blank")
product_args.add_argument('img', type=str)
product_args.add_argument('price', type=float, required=True, help="Price is required")
product_args.add_argument('quantity', type=int, required=True, help="Quantity is required")
product_args.add_argument('gender', type=str)
product_args.add_argument('sizes', type=str)
product_args.add_argument('colors', type=validate_hex_colors, help="Colors must be hex format (#RRGGBB), comma-separated (e.g., #FF0000,#00FF00)")
product_args.add_argument('sold', type=int)
product_args.add_argument('discount_id', type=int)

# ---------------- DISCOUNT ----------------
discount_args = reqparse.RequestParser()
discount_args.add_argument('value', type=float, required=True, help="Discount value is required")

# ---------------- ORDER ----------------
order_args = reqparse.RequestParser()
order_args.add_argument('status', type=str)
order_args.add_argument('address', type=str)

def validate_single_hex_color(value):
    """Validate that a single color is in hex format (#RRGGBB)"""
    if not value:
        return value
    
    hex_pattern = re.compile(r'^#[0-9A-Fa-f]{6}$')
    if not hex_pattern.match(value.strip()):
        raise ValueError(f"Invalid hex color format: {value}. Expected format: #RRGGBB (e.g., #FF0000)")
    
    return value.strip()

# ---------------- ORDER ITEM ----------------
order_item_args = reqparse.RequestParser()
order_item_args.add_argument('amount', type=int, required=True, help="Amount is required")
order_item_args.add_argument('size', type=str)
order_item_args.add_argument('color', type=validate_single_hex_color, help="Color must be hex format (#RRGGBB, e.g., #FF0000)")
order_item_args.add_argument('order_id', type=int, required=True, help="Order ID is required")
order_item_args.add_argument('product_id', type=int, required=True, help="Product ID is required")

# ---------------- CART ITEM ----------------
cart_item_args = reqparse.RequestParser()
cart_item_args.add_argument('amount', type=int, required=True, help="Amount is required")
cart_item_args.add_argument('size', type=str)
cart_item_args.add_argument('color', type=validate_single_hex_color, help="Color must be hex format (#RRGGBB, e.g., #FF0000)")
cart_item_args.add_argument('product_id', type=int, required=True, help="Product ID is required")

# ---------------- FAVOURITE ----------------
favourite_args = reqparse.RequestParser()
favourite_args.add_argument(
    "product_id",
    type=int,
    required=True,
    help="product_id is required"
)

# SEARCH

search_args = reqparse.RequestParser()
search_args.add_argument("query", type=str, required=True)
search_args.add_argument("size", type=str)
search_args.add_argument("gender", type=str)
search_args.add_argument("withDiscount", type=lambda x: x in [True, "true", "True", 1], default=False)
search_args.add_argument("price_min", type=float, default=0)
search_args.add_argument("price_max", type=float, default=10**9)





product_update_args = reqparse.RequestParser()
product_update_args.add_argument('name', type=str)
product_update_args.add_argument('img', type=str)
product_update_args.add_argument('price', type=float)
product_update_args.add_argument('quantity', type=int)
product_update_args.add_argument('gender', type=str)
product_update_args.add_argument('sizes', type=str)
product_update_args.add_argument('colors', type=validate_hex_colors)
product_update_args.add_argument('sold', type=int)
product_update_args.add_argument('discount_id', type=int)
