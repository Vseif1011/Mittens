from operator import and_
from flask_restful import Resource, marshal_with
from sqlalchemy import or_, func
from models import (
    db,
    User,
    Product,
    Discount,
    Order,
    OrderItem,
    CartItem,
    Favourite
)
from db_fields import (
    userFields,
    productFields,
    discountFields,
    orderFields,
    orderItemFields,
    cartItemFields,
    favouriteFields
)
from reqparse import *
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import request 


# ---------------- USER ----------------
class UserListResource(Resource):
    @marshal_with(userFields)
    def post(self):
        data = user_args.parse_args()
        user = User(**data)
        db.session.add(user)
        db.session.commit()
        return user, 201


class UserResource(Resource):
    @marshal_with(userFields)
    def get(self, user_id):
        return User.query.get_or_404(user_id)

    def delete(self, user_id):
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return {"message": "User deleted"}, 204
    
class UserProfileResource(Resource):
    @jwt_required()
    def get(self):
        """
        Returns the profile of the currently logged-in user.
        Excludes the password field.
        """
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return {"message": "User not found"}, 404
        
        user_data = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone_number": user.phone_number,
            "address": user.address,
            "gender": user.gender,
        }

        return {"user": user_data}, 200

    @jwt_required()
    def patch(self):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user:
            return {"message": "User not found"}, 404

        data = profile_update_args.parse_args()

        # Update only provided fields
        for field, value in data.items():
            if value is not None:
                setattr(user, field, value)

        db.session.commit()

        return {"message": "Profile updated successfully"}, 200

# ---------------- PRODUCT ----------------
class ProductListResource(Resource):
    @marshal_with(productFields)
    def get(self):
        products = Product.query.all()
        return products, 200
    
    @marshal_with(productFields)
    def post(self):
        try:
            data = product_args.parse_args()
            product = Product(**data)
            db.session.add(product)
            db.session.commit()
            return product, 201
        except Exception as e:
            db.session.rollback()
            return {"error": str(e), "message": "Failed to create product"}, 400


class ProductResource(Resource):
    @marshal_with(productFields)
    def get(self, product_id):
        return Product.query.get_or_404(product_id)

    def delete(self, product_id):
        product = Product.query.get_or_404(product_id)
        db.session.delete(product)
        db.session.commit()
        return {"message": "Product deleted"}, 204


# ---------------- DISCOUNT ----------------
class DiscountListResource(Resource):
    @marshal_with(discountFields)
    def post(self):
        data = discount_args.parse_args()
        discount = Discount(**data)
        db.session.add(discount)
        db.session.commit()
        return discount, 201


class DiscountResource(Resource):
    @marshal_with(discountFields)
    def get(self, discount_id):
        return Discount.query.get_or_404(discount_id)




# ---------------- ORDER ITEM ----------------
class OrderItemListResource(Resource):
    @marshal_with(orderItemFields)
    def post(self):
        data = order_item_args.parse_args()
        item = OrderItem(**data)
        db.session.add(item)
        db.session.commit()
        return item, 201


# ---------------- CART ITEM ----------------
class CartItemListResource(Resource):
    @marshal_with(cartItemFields)
    def post(self):
        data = cart_item_args.parse_args()
        item = CartItem(**data)
        db.session.add(item)
        db.session.commit()
        return item, 201


# ---------------- FAVOURITE ----------------
class FavouriteListResource(Resource):

    @jwt_required()
    @marshal_with(favouriteFields)
    def post(self):
        data = favourite_args.parse_args()

        user_id = get_jwt_identity()
        product_id = data["product_id"]

        fav = Favourite(
            user_id=user_id,
            product_id=product_id
        )

        db.session.add(fav)
        db.session.commit()

        return fav, 201

class SearchResource(Resource):
    def post(self):
        try:
            data = request.get_json()

            query = data.get("query", "").strip()
            size = data.get("size", "").strip()
            gender = data.get("gender", "").strip()
            with_discount = data.get("with_discount", False)
            price_min = data.get("price_min", 0)
            price_max = data.get("price_max", 1_000_000)

            filters = []

            # 1. Search Logic
            if query:
                filters.append(Product.name.ilike(f"%{query}%"))

            # 2. Size Logic
            if size:
                filters.append(Product.sizes.ilike(f"%{size}%"))

            # 3. Gender Logic (Includes Unisex)
            if gender:
                filters.append(or_(
                    func.lower(Product.gender) == gender.lower(),
                    func.lower(Product.gender) == 'unisex'
                ))

            # 4. Price Logic
            filters.append(Product.price >= price_min)
            filters.append(Product.price <= price_max)

            # 5. Discount Logic
            if with_discount:
                filters.append(Product.discount_id.isnot(None))

            # Execute Query
            products = Product.query.filter(*filters).all()

            # 6. Format Full Result
            result = [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "gender": p.gender,
                    "sizes": p.sizes,
                    "img": p.img,
                    # Include colors/quantity/sold if they exist in your model
                    "colors": getattr(p, 'colors', None), 
                    "quantity": getattr(p, 'quantity', None),
                    "sold": getattr(p, 'sold', None),
                    "discount_id": p.discount_id
                }
                for p in products
            ]

            return result, 200

        except Exception as e:
            return {"error": str(e)}, 500

class ProductUpdateResource(Resource):
    def put(self, product_id):
        product = Product.query.get_or_404(product_id)
        data = product_update_args.parse_args()  # reuse your existing parser

        # Update all fields if provided
        for key, value in data.items():
            if value is not None:
                setattr(product, key, value)

        try:
            db.session.commit()
            return {"message": "Product updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"error": str(e), "message": "Failed to update product"}, 400
