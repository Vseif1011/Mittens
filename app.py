from flask import Flask
from flask_restful import Api
from flask_jwt_extended import JWTManager
from models import db
from resources import *
from auth.routes import auth_bp
from home.routes import homeBp
from favourite.routes import favourites_bp
from datetime import timedelta 
from cart.routes import cart_bp
from order.routes import order_bp



app = Flask(__name__)



app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['JWT_SECRET_KEY'] = "uY3t8Gk9pX2sA7dFq1vB6mR0zLwP4nHsKcJ5eT2yQ9vM0bGf"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=100)

db.init_app(app)
jwt = JWTManager(app)

# Create database tables if they don't exist
with app.app_context():
    db.create_all()

# Create Flask-RESTful Api with catch_all_404s=False to prevent interference with blueprint routes
api = Api(app, catch_all_404s=False)

# Register Flask-RESTful resources FIRST (before blueprints)
# ------------------- USERS -------------------
api.add_resource(UserListResource, '/users')                   # List / Create users
api.add_resource(UserResource, '/users/<int:user_id>')         # Get / Delete single user
api.add_resource(UserProfileResource, '/profile')              # Logged-in user profile

# ------------------- PRODUCTS -------------------
api.add_resource(ProductListResource, '/products')             # List / Create products
api.add_resource(ProductResource, '/products/<int:product_id>')# Get / Delete single product
api.add_resource(ProductUpdateResource, '/products/<int:product_id>/update')  # Update product

# ------------------- DISCOUNTS -------------------
api.add_resource(DiscountListResource, '/discounts')            # Create / List discounts
api.add_resource(DiscountResource, '/discounts/<int:discount_id>')  # Get single discount

# ------------------- SEARCH -------------------
api.add_resource(SearchResource, "/search")                    # Search products

# ------------------- ORDER ITEMS -------------------
api.add_resource(OrderItemListResource, '/order-items')        # Add order items

# ------------------- CART ITEMS -------------------
api.add_resource(CartItemListResource, '/cart-items')          # Add cart items

# ------------------- FAVOURITES -------------------
api.add_resource(FavouriteListResource, '/favourites')         # Add favourites

# Register blueprints AFTER Flask-RESTful resources
app.register_blueprint(auth_bp)
app.register_blueprint(homeBp)
app.register_blueprint(favourites_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(order_bp)

if __name__ == '__main__':
    # Print routes on startup for debugging
    print("\n=== Registered Routes ===")
    for rule in sorted(app.url_map.iter_rules(), key=lambda x: x.rule):
        methods = list(rule.methods - {'HEAD', 'OPTIONS'})
        endpoint = rule.endpoint
        print(f"{rule.rule:40} {', '.join(methods):30} -> {endpoint}")

    
    # Verify Flask-RESTful routes specifically
    print("=== Flask-RESTful Routes ===")
    flask_restful_routes = [rule for rule in app.url_map.iter_rules() if 'flask_restful' in str(rule.endpoint) or rule.endpoint.startswith('product') or rule.endpoint.startswith('user')]
    for rule in flask_restful_routes:
        methods = list(rule.methods - {'HEAD', 'OPTIONS'})
        print(f"{rule.rule:40} {methods}")
    print("===========================\n")
    
    app.run(debug=True)
