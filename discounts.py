from app import app, db
from models import Product, Discount

with app.app_context():
    # Create a discount
    discount = Discount(value=40)  # 20% off
    db.session.add(discount)
    db.session.commit()

    # Assign the discount to a product
    product = Product.query.first()
    if product:
        product.discount_id = discount.id
        db.session.commit()

    print("Discount added and assigned to product.")
