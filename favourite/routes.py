from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Favourite, Product, Discount
from home.routes import serializeProduct  # import the same serializer

favourites_bp = Blueprint("favourites", __name__, url_prefix="/favourites")


@favourites_bp.route("", methods=["GET"])
@jwt_required()
def get_favourites():
    user_id = get_jwt_identity()  # already int or str; can cast if needed

    # Query all products the user has favourited
    favourites = (
        db.session.query(Product)
        .join(Favourite, Favourite.product_id == Product.id)
        .filter(Favourite.user_id == user_id)
        .all()
    )

    # Serialize using the same function as /home route
    result = [serializeProduct(p) for p in favourites]

    return jsonify(result), 200


@favourites_bp.route("/<int:product_id>", methods=["POST"])
@jwt_required()
def toggle_favourite(product_id):
    user_id = get_jwt_identity()

    favourite = Favourite.query.filter_by(
        user_id=user_id,
        product_id=product_id
    ).first()

    if favourite:
        db.session.delete(favourite)
        db.session.commit()
        return {"message": "Removed from favourites", "isFavourite": False}, 200

    new_favourite = Favourite(
        user_id=user_id,
        product_id=product_id
    )

    db.session.add(new_favourite)
    db.session.commit()

    return {"message": "Added to favourites", "isFavourite": True}, 201
