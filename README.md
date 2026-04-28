# Mittens — Backend API

A RESTful backend for a clothing e-commerce application built with **Flask**, **Flask-RESTful**, **Flask-SQLAlchemy**, and **JWT authentication**.

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment & Configuration](#environment--configuration)
- [Database Models](#database-models)
- [API Reference](#api-reference)
  - [Auth](#auth)
  - [Users](#users)
  - [Profile](#profile)
  - [Products](#products)
  - [Discounts](#discounts)
  - [Search](#search)
  - [Home](#home)
  - [Cart](#cart)
  - [Orders](#orders)
  - [Favourites](#favourites)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web framework | Flask 3.x |
| REST layer | Flask-RESTful 0.3 |
| ORM | Flask-SQLAlchemy / SQLAlchemy 2 |
| Authentication | Flask-JWT-Extended |
| Database | SQLite (file: `instance/app.db`) |
| Password hashing | Werkzeug |

---

## Project Structure

```
Mittens/
├── app.py              # Application factory & route registration
├── models.py           # SQLAlchemy models
├── resources.py        # Flask-RESTful resources
├── db_fields.py        # Marshal fields (response serialisation)
├── reqparse.py         # Request parsers
├── create_db.py        # Helper to create DB tables
├── discounts.py        # Discount utilities
├── ngrok.py            # Ngrok tunnel helper
├── requirements.txt    # Python dependencies
├── auth/
│   └── routes.py       # Register, login, /me
├── home/
│   └── routes.py       # Home feed (top discounts & top sellers)
├── cart/
│   └── routes.py       # Cart management
├── order/
│   └── routes.py       # Order management
└── favourite/
    └── routes.py       # Favourites management
```

---

## Getting Started

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Vseif1011/Mittens.git
cd Mittens

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the development server
python app.py
```

The server starts at `http://127.0.0.1:5000` by default.

> The database file (`instance/app.db`) is created automatically on first run.

---

## Environment & Configuration

Configuration lives in `app.py`. Key settings:

| Setting | Default | Description |
|---|---|---|
| `SQLALCHEMY_DATABASE_URI` | `sqlite:///app.db` | Database connection string |
| `JWT_SECRET_KEY` | (hardcoded) | Secret used to sign JWT tokens — **change in production** |
| `JWT_ACCESS_TOKEN_EXPIRES` | 100 days | Token lifetime |

---

## Database Models

| Model | Table | Key Fields |
|---|---|---|
| `User` | `users` | `id`, `name`, `email`, `password`, `phone_number`, `address`, `gender` |
| `Product` | `products` | `id`, `name`, `img`, `price`, `quantity`, `gender`, `sizes`, `colors`, `sold`, `discount_id` |
| `Discount` | `discounts` | `id`, `value` (percentage) |
| `Order` | `orders` | `id`, `order_date`, `status`, `address`, `user_id` |
| `OrderItem` | `order_items` | `id`, `amount`, `size`, `color`, `order_id`, `product_id` |
| `CartItem` | `cart_items` | `id`, `amount`, `size`, `color`, `user_id`, `product_id` |
| `Favourite` | `favourites` | `id`, `user_id`, `product_id` |

---

## API Reference

> Routes marked with 🔒 require a valid JWT token in the `Authorization: Bearer <token>` header.

---

### Auth

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/register` | Register a new user |
| `POST` | `/auth/login` | Login and receive an access token |
| `GET` | `/auth/me` 🔒 | Get the currently authenticated user |

**Register — Request Body**
```json
{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "password": "secret",
  "phone_number": "01012345678",
  "address": "123 Main St"
}
```

**Login — Request Body**
```json
{
  "email": "jane@example.com",
  "password": "secret"
}
```

**Login — Response**
```json
{
  "access_token": "<jwt>",
  "user_id": 1
}
```

---

### Users

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/users` | Create a user |
| `GET` | `/users/<user_id>` | Get a user by ID |
| `DELETE` | `/users/<user_id>` | Delete a user by ID |

---

### Profile

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/profile` 🔒 | Get the logged-in user's profile |
| `PATCH` | `/profile` 🔒 | Update the logged-in user's profile |

**PATCH — Request Body** (all fields optional)
```json
{
  "name": "New Name",
  "phone_number": "01098765432",
  "address": "456 New St"
}
```

---

### Products

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/products` | List all products |
| `POST` | `/products` | Create a product |
| `GET` | `/products/<product_id>` | Get a product by ID |
| `DELETE` | `/products/<product_id>` | Delete a product |
| `PUT` | `/products/<product_id>/update` | Update a product |

**Create Product — Request Body**
```json
{
  "name": "Classic T-Shirt",
  "img": "https://example.com/image.jpg",
  "price": 29.99,
  "quantity": 100,
  "gender": "unisex",
  "sizes": "S,M,L,XL",
  "colors": "#FFFFFF,#000000"
}
```

> `sizes` — comma-separated string (e.g. `"S,M,L,XL"`).  
> `colors` — comma-separated hex values (e.g. `"#FF0000,#00FF00"`).

---

### Discounts

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/discounts` | Create a discount |
| `GET` | `/discounts/<discount_id>` | Get a discount by ID |

**Create Discount — Request Body**
```json
{
  "value": 20
}
```

> `value` is a percentage (e.g. `20` = 20% off).

---

### Search

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/search` | Search & filter products |

**Request Body** (all fields optional)
```json
{
  "query": "shirt",
  "size": "M",
  "gender": "female",
  "with_discount": true,
  "price_min": 10,
  "price_max": 100
}
```

---

### Home

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/home` | Get top discounts & top sellers (JWT optional — filters by gender when authenticated) |
| `DELETE` | `/home/deleteProduct/<product_id>` 🔒 | Delete a single product |
| `DELETE` | `/home/deleteProducts` 🔒 | Delete multiple products |

**GET /home — Response**
```json
{
  "topDiscounts": [...],
  "topSellers": [...],
  "topDiscountsCount": 5,
  "topSellersCount": 10
}
```

**DELETE /home/deleteProducts — Request Body**
```json
{
  "product_ids": [1, 2, 3]
}
```

---

### Cart

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/cart` 🔒 | Get the current user's cart |
| `POST` | `/cart` 🔒 | Add an item to the cart |
| `PUT` | `/cart/<item_id>` 🔒 | Update the amount of a cart item |
| `DELETE` | `/cart/<item_id>` 🔒 | Remove an item from the cart |

**POST /cart — Request Body**
```json
{
  "product_id": 5,
  "amount": 2,
  "size": "M",
  "color": "#FF0000"
}
```

> Adding the same product with the same `size` and `color` increments the existing item's amount.

---

### Orders

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/orders` 🔒 | Place an order from the current cart |
| `GET` | `/orders` 🔒 | Get the current user's orders |

**POST /orders — Request Body**
```json
{
  "address": "123 Delivery St"
}
```

> Placing an order moves all cart items into an order, clears the cart, and increments each product's `sold` counter.

---

### Favourites

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/favourites` 🔒 | Get the current user's favourite products |
| `POST` | `/favourites/<product_id>` 🔒 | Toggle a product as favourite (add / remove) |

**POST /favourites/\<product_id\> — Response**
```json
{
  "message": "Added to favourites",
  "isFavourite": true
}
```
