# VIKMO Assignment - Channel Sync & Order Engine

## Project Overview
This project is a backend system built using Django and Django REST Framework.  
It simulates a sales order and inventory system for an auto-parts distributor.

## Tech Stack
- Python 3.14
- Django 6
- Django REST Framework
- SQLite (default DB)

---

## Features Implemented

### Product Management
- Create, update, delete products
- SKU-based unique identification
- External channel integration support

### Inventory Management
- One-to-one mapping with products
- Stock tracking system

### Dealer Management
- Dealer registration and management

### Order System
- Create draft orders
- Confirm orders (stock validation + deduction)
- Deliver orders
- Order status flow: DRAFT → CONFIRMED → DELIVERED

### Concurrency Handling
- Used `select_for_update()` to prevent overselling
- Atomic transactions for safe stock updates

### Channel Sync
- Sync products from external channel feed
- Create new products if not existing
- Update existing products based on SKU or external_id
- Idempotent operation (no duplicates)

---

## API Endpoints

### Products
- GET /api/products/
- POST /api/products/

### Orders
- POST /api/orders/{id}/confirm/
- POST /api/orders/{id}/deliver/

### Channel Sync
- POST /api/sync/channel/

---

## Setup Instructions

```bash
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver