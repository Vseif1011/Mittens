from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db, Product, User, Discount, Favourite

homeBp = Blueprint('home', __name__, url_prefix='/home')


def serializeProduct(product):
    """Helper function to serialize a product"""
    productDict = {
        'id': product.id,
        'name': product.name,
        'img': product.img,
        'price': product.price,
        'quantity': product.quantity,
        'gender': product.gender,
        'sizes': product.sizes,
        'colors': product.colors,
        'sold': product.sold,
        'discountId': product.discount_id
    }

    # Include discount value if product has a discount
    if product.discount_id and product.discount:
        productDict['discountValue'] = product.discount.value
        productDict['discountedPrice'] = (
            product.price * (1 - product.discount.value / 100)
        )

    return productDict


def getGenderFilter(userGender):
    """Return SQLAlchemy filter expression for user gender"""
    if userGender:
        return db.or_(
            Product.gender.is_(None),
            db.func.lower(Product.gender) == 'unisex',
            db.func.lower(Product.gender) == userGender
        )
    return None


@homeBp.route('', methods=['GET'])
@jwt_required(optional=True)
def getProducts():
    """
    Get top discounts and top sellers based on user authorization:
    - If user is authorized: return products matching user's gender + unisex products
    - If user is not authorized: return all products
    """
    userGender = None

    # Get user gender if authorized
    userId = get_jwt_identity()
    if userId:
        user = User.query.get(userId)
        if user and user.gender:
            userGender = user.gender.lower()

    # Base query
    baseQuery = Product.query
    genderFilter = getGenderFilter(userGender)
    if genderFilter is not None:
        baseQuery = baseQuery.filter(genderFilter)

    # Top discounts
    topDiscounts = (
        baseQuery
        .filter(Product.discount_id.isnot(None))
        .join(Discount)
        .order_by(Discount.value.desc())
        .limit(10)
        .all()
    )

    # Top sellers
    topSellers = (
        baseQuery
        .order_by(Product.sold.desc())
        .limit(10)
        .all()
    )

    # Serialize products
    topDiscountsList = [serializeProduct(p) for p in topDiscounts]
    topSellersList = [serializeProduct(p) for p in topSellers]

    return {
        "topDiscounts": topDiscountsList,
        "topSellers": topSellersList,
        "topDiscountsCount": len(topDiscountsList),
        "topSellersCount": len(topSellersList)
    }, 200


@homeBp.route('/deleteProduct/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"message": "Product not found"}), 404

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "message": "Product deleted successfully",
        "product_id": product_id
    }), 200


@homeBp.route('/deleteProducts', methods=['DELETE'])
@jwt_required()
def delete_multiple_products():
    """
    Delete multiple products by IDs.
    Also removes related favourites to avoid IntegrityError.
    """
    data = request.get_json()
    if not data or "product_ids" not in data:
        return jsonify({"message": "product_ids list is required"}), 400

    product_ids = data["product_ids"]
    if not isinstance(product_ids, list) or not product_ids:
        return jsonify({"message": "product_ids must be a non-empty list"}), 400

    try:
        # Delete related favourites first
        db.session.query(Favourite).filter(Favourite.product_id.in_(product_ids)).delete(synchronize_session=False)

        # Delete products
        deleted_count = db.session.query(Product).filter(Product.id.in_(product_ids)).delete(synchronize_session=False)

        db.session.commit()
        return jsonify({
            "message": f"Deleted {deleted_count} products successfully."
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "message": "An error occurred while deleting products.",
            "error": str(e)
        }), 500
