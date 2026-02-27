from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, CartItem, Product

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


# =========================
# Helpers (Serializers)
# =========================

def serialize_product(product):
    """Return full product info"""
    data = {
        "id": product.id,
        "name": product.name,
        "img": product.img,
        "price": product.price,
        "quantity": product.quantity,
        "gender": product.gender,
        "sizes": product.sizes,
        "colors": product.colors,
        "sold": product.sold,
        "discount_id": product.discount_id,
    }

    # Include discount info if exists
    if hasattr(product, "discount") and product.discount:
        data["discountValue"] = product.discount.value
        data["discountedPrice"] = product.price * (1 - product.discount.value / 100)

    return data


def serialize_cart_item(item):
    """Return cart item with its own id and embedded product"""
    return {
        "id": item.id,  # cart item id
        "amount": item.amount,
        "size": item.size,
        "color": item.color,
        "product": serialize_product(item.product)
    }


# =========================
# GET Cart Items
# =========================

@cart_bp.route("", methods=["GET"])
@jwt_required()
def get_cart_items():
    user_id = get_jwt_identity()

    cart_items = CartItem.query.filter_by(user_id=user_id).all()

    # Return a list of cart items, each with its own id and full product info
    return jsonify([serialize_cart_item(item) for item in cart_items]), 200

@cart_bp.route("", methods=["POST"])
@jwt_required()
def add_cart_item():
    data = request.get_json()

    user_id = get_jwt_identity()
    product_id = data.get("product_id")
    amount = data.get("amount", 1)
    size = data.get("size")
    color = data.get("color")

    if not product_id:
        return {"message": "product_id is required"}, 400

    product = Product.query.get_or_404(product_id)

    # Check if same product already exists (same size & color)
    existing_item = CartItem.query.filter_by(
        user_id=user_id,
        product_id=product_id,
        size=size,
        color=color
    ).first()

    if existing_item:
        existing_item.amount += amount
    else:
        cart_item = CartItem(
            user_id=user_id,
            product_id=product_id,
            amount=amount,
            size=size,
            color=color
        )
        db.session.add(cart_item)

    db.session.commit()
    return {"message": "Item added to cart"}, 201


# =========================
# Update Cart Item Amount
# =========================

@cart_bp.route("/<int:item_id>", methods=["PUT"])
@jwt_required()
def update_cart_item(item_id):
    data = request.get_json()
    amount = data.get("amount")

    if amount is None or amount < 1:
        return {"message": "Valid amount is required"}, 400

    user_id = get_jwt_identity()
    cart_item = CartItem.query.filter_by(
        id=item_id,
        user_id=user_id
    ).first_or_404()

    cart_item.amount = amount
    db.session.commit()

    return {"message": "Cart item updated"}, 200


# =========================
# Remove Cart Item
# =========================

@cart_bp.route("/<int:item_id>", methods=["DELETE"])
@jwt_required()
def remove_cart_item(item_id):
    user_id = get_jwt_identity()

    cart_item = CartItem.query.filter_by(
        id=item_id,
        user_id=user_id
    ).first_or_404()

    db.session.delete(cart_item)
    db.session.commit()

    return {"message": "Cart item removed"}, 200
