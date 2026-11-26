# NoSQL Product Catalogue

**BIT3360 – Advanced Databases Group Assignment**

A Python and MongoDB product catalogue demonstrating document-oriented data modelling, schema validation, indexes and CRUD operations.

## 1. Project Overview

This project implements a product catalogue using MongoDB as the NoSQL database and Python with PyMongo as the database driver.

The catalogue stores common product information alongside category-specific attributes, embedded variants and reviews.

### Main Features

- Create products and insert multiple products.
- Retrieve products by SKU, category or paginated listing.
- Update product variant stock with conditional atomic updates.
- Delete products using their unique SKU.
- Validate product and category documents using MongoDB JSON Schema validators.
- Use indexes to support catalogue queries and enforce unique product SKUs.

## 2. Technology Stack

- **Database:** MongoDB 8.0
- **Database driver:** PyMongo 4.20.0
- **Programming language:** Python 3.14.10
- **Containerisation:** Docker
- **Development environment:** Kali Linux

## 3. Project Structure

```text
nosql-catalogue/
├── docs/
│   └── data_model.md
├── scripts/
│   ├── run_mongo.sh
│   ├── setup_db.py
│   └── seed_data.py
├── src/
│   ├── catalogue.py
│   └── db.py
├── requirements.txt
├── test_stock_validation.py
└── README.md
```

## 4. Requirements

- Linux system or compatible environment.
- Docker installed and running.
- Python 3.10 or newer.
- pip.

## 5. Installation and Setup

Run these commands from the project root directory.

### Step 1: Start MongoDB

```bash
chmod +x scripts/run_mongo.sh
./scripts/run_mongo.sh
```

This starts a MongoDB 8.0 container named `catalogue-mongo`, exposes port `27017` and stores database files in the Docker volume `catalogue-mongo-data`.

### Step 2: Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the database structure

```bash
python -m scripts.setup_db
```

This creates or updates the `catalogue` database collections, applies validation rules and ensures the required indexes.

### Step 5: Load sample data

```bash
python -m scripts.seed_data
```

This populates the database with sample categories and products.

**Note:** Run the database setup before loading the sample data.

## 6. Database Structure

The prototype uses two collections:

- **categories:** Stores category names, descriptions and parent-category references.
- **products:** Stores product details, embedded attributes, variants, reviews and rating summaries.

Products reference categories using `category_id`. Product-owned data such as variants and reviews is embedded in product documents.

See `docs/data_model.md` for further details.

## 7. CRUD Operations

The main catalogue operations are implemented in `src/catalogue.py`.

| Operation | Function |
|---|---|
| Create | `add_product()` and `add_products()` |
| Read | `get_product_by_sku()`, `get_products_by_category()` and `list_products()` |
| Update | `update_variant_stock()` |
| Delete | `delete_product()` |

The stock update uses a conditional atomic MongoDB update to prevent stock from being reduced below zero.

## 8. Database Access

Open the MongoDB shell:

```bash
docker exec -it catalogue-mongo mongosh catalogue
```

Check the number of products and categories:

```javascript
db.products.countDocuments()
db.categories.countDocuments()
```

Display product documents:

```javascript
db.products.find().pretty()
```

Display product indexes:

```javascript
db.products.getIndexes()
```

## 9. Testing

Compile the Python source files:

```bash
python -m compileall -q src scripts
```

The project also includes `test_stock_validation.py` for stock-update input validation.

Run tests only after ensuring their database configuration and test data are correctly prepared.

## 10. Stopping MongoDB

Stop the container without deleting the stored database volume:

```bash
docker stop catalogue-mongo
```

To remove the container and its stored database data completely:

```bash
docker rm -f catalogue-mongo
docker volume rm catalogue-mongo-data
```

**Warning:** Removing the Docker volume permanently deletes the database data stored in it.

## 11. Data and Security Notice

This prototype uses sample data for academic demonstration. Do not insert real personal or confidential information.
