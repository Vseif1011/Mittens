from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Order, OrderItem, CartItem, Product

order_bp = Blueprint("orders", __name__, url_prefix="/orders")


# =========================
# Helpers
# =========================

def serialize_cart_item(item):
    """Serialize order/cart item including full product info"""
    return {
        "id": item.id,  # CartItem or OrderItem id
        "product": {
            "id": item.product.id,
            "name": item.product.name,
            "img": item.product.img,
            "price": item.product.price,
            "quantity": item.product.quantity,
            "gender": item.product.gender,
            "sizes": item.product.sizes,
            "colors": item.product.colors,
            "sold": item.product.sold,
            "discount_id": item.product.discount_id
        },
        "amount": item.amount,
        "size": item.size,
        "color": item.color
    }


# =========================
# Create Order from Cart
# =========================

@order_bp.route("", methods=["POST"])
@jwt_required()
def add_order():
    data = request.get_json() or {}
    address = data.get("address")
    user_id = get_jwt_identity()

    if not address:
        return {"message": "Address is required"}, 400

    # Get cart items
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return {"message": "Cart is empty"}, 400

    # Create order
    order = Order(user_id=user_id, address=address)
    db.session.add(order)
    db.session.flush()  # get order.id

    # Move cart items to order items
    for item in cart_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            amount=item.amount,
            size=item.size,
            color=item.color
        )
        db.session.add(order_item)
        item.product.sold += item.amount
        db.session.delete(item)  # Remove from cart

    db.session.commit()

    # Return the order in cart-like structure
    return jsonify({
        "id": order.id,
        "items": [serialize_cart_item(oi) for oi in order.items],
        "address": order.address,
        "status": order.status,
        "order_date": order.order_date.isoformat()
    }), 201


# =========================
# Get Orders
# =========================

@order_bp.route("", methods=["GET"])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    orders = Order.query.filter_by(user_id=user_id).all()

    result = []
    for order in orders:
        result.append({
            "id": order.id,
            "items": [serialize_cart_item(item) for item in order.items],
            "address": order.address,
            "status": order.status,
            "order_date": order.order_date.isoformat()
        })

    return jsonify(result), 200
