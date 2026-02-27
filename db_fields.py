from flask_restful import fields

userFields = {
    'id': fields.Integer,
    'name': fields.String,
    'email': fields.String,
    'phone_number': fields.String,
    'address': fields.String,
    'gender': fields.String
}

productFields = {
    'id': fields.Integer,
    'name': fields.String,
    'img': fields.String,
    'price': fields.Float,
    'quantity': fields.Integer,
    'gender': fields.String,
    'sizes': fields.String,
    'colors': fields.String,
    'sold': fields.Integer,
    'discount_id': fields.Integer
}

discountFields = {
    'id': fields.Integer,
    'value': fields.Float
}

orderFields = {
    'id': fields.Integer,
    'order_date': fields.DateTime,
    'status': fields.String,
    'address': fields.String,
    'user_id': fields.Integer
}

orderItemFields = {
    'id': fields.Integer,
    'amount': fields.Integer,
    'size': fields.String,
    'color': fields.String,
    'order_id': fields.Integer,
    'product_id': fields.Integer
}

cartItemFields = {
    'id': fields.Integer,
    'amount': fields.Integer,
    'size': fields.String,
    'color': fields.String,
    'user_id': fields.Integer,
    'product_id': fields.Integer
}

favouriteFields = {
    'id': fields.Integer,
    'user_id': fields.Integer,
    'product_id': fields.Integer
}
