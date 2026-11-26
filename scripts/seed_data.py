"""Seed the catalogue database with sample categories and products."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from bson.decimal128 import Decimal128
from pymongo.database import Database
from pymongo.errors import PyMongoError

from src.db import get_db


def decimal(value: str) -> Decimal128:
    """Convert a money string to Decimal128 for exact BSON storage."""
    return Decimal128(Decimal(value))


def utc(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> datetime:
    """Build a timezone-aware UTC datetime stored as a BSON date."""
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


# Categories use stable _id slugs so re-running the script updates, not duplicates.
CATEGORIES: list[dict[str, Any]] = [
    {
        "_id": "electronics",
        "name": "Electronics",
        "parent_id": None,
        "description": "Electronic devices and accessories",
    },
    {
        "_id": "laptops",
        "name": "Laptops",
        "parent_id": "electronics",
        "description": "Portable computers for work and study",
    },
    {
        "_id": "smartphones",
        "name": "Smartphones",
        "parent_id": "electronics",
        "description": "Mobile phones and communication devices",
    },
    {
        "_id": "clothing",
        "name": "Clothing",
        "parent_id": None,
        "description": "Apparel and wearable items",
    },
    {
        "_id": "t-shirts",
        "name": "T-Shirts",
        "parent_id": "clothing",
        "description": "Casual short-sleeve shirts",
    },
    {
        "_id": "groceries",
        "name": "Groceries",
        "parent_id": None,
        "description": "Everyday food and household essentials",
    },
]


# Each product includes all fields required by PRODUCT_VALIDATOR.
PRODUCTS: list[dict[str, Any]] = [
    {
        "sku": "LAP-001",
        "name": "Lenovo ThinkPad T14",
        "category_id": "laptops",
        "brand": "Lenovo",
        "price": decimal("14999.00"),
        "currency": "ZMW",
        "attributes": {
            "ram_gb": 16,
            "cpu": "Intel Core i7-1355U",
            "storage_gb": 512,
            "screen_inches": 14.0,
            "warranty_months": 24,
        },
        "tags": ["laptop", "business", "16gb"],
        "variants": [
            {
                "variant_sku": "LAP-001-16-512",
                "options": {"ram_gb": 16, "storage_gb": 512},
                "price": decimal("14999.00"),
                "stock": 7,
            },
            {
                "variant_sku": "LAP-001-32-1024",
                "options": {"ram_gb": 32, "storage_gb": 1024},
                "price": decimal("18999.00"),
                "stock": 3,
            },
        ],
        "reviews": [
            {
                "review_id": "rev-lap-001-1",
                "author": "sample_user_1",
                "rating": 5,
                "title": "Fast for coursework",
                "comment": "Compiles large projects without slowing down.",
                "created_at": utc(2026, 10, 2, 9, 0),
            }
        ],
        "rating_summary": {"count": 1, "sum": 5},
        "created_at": utc(2026, 9, 1, 8, 0),
        "updated_at": utc(2026, 10, 2, 9, 0),
    },
    {
        "sku": "LAP-002",
        "name": "HP Pavilion 15",
        "category_id": "laptops",
        "brand": "HP",
        "price": decimal("11250.00"),
        "currency": "ZMW",
        "attributes": {
            "ram_gb": 8,
            "cpu": "AMD Ryzen 5 7530U",
            "storage_gb": 512,
            "screen_inches": 15.6,
            "warranty_months": 12,
        },
        "tags": ["laptop", "student", "value"],
        "variants": [
            {
                "variant_sku": "LAP-002-8-512",
                "options": {"ram_gb": 8, "storage_gb": 512},
                "price": decimal("11250.00"),
                "stock": 10,
            }
        ],
        "reviews": [],
        "rating_summary": {"count": 0, "sum": 0},
        "created_at": utc(2026, 9, 5, 10, 0),
        "updated_at": utc(2026, 9, 5, 10, 0),
    },
    {
        "sku": "PHN-001",
        "name": "Samsung Galaxy A35",
        "category_id": "smartphones",
        "brand": "Samsung",
        "price": decimal("6499.00"),
        "currency": "ZMW",
        "attributes": {
            "ram_gb": 8,
            "storage_gb": 128,
            "screen_inches": 6.6,
            "network": "5G",
            "battery_mah": 5000,
        },
        "tags": ["smartphone", "android", "5g"],
        "variants": [
            {
                "variant_sku": "PHN-001-BLK-128",
                "options": {"color": "Black", "storage_gb": 128},
                "price": decimal("6499.00"),
                "stock": 15,
            },
            {
                "variant_sku": "PHN-001-BLU-256",
                "options": {"color": "Blue", "storage_gb": 256},
                "price": decimal("7299.00"),
                "stock": 8,
            },
        ],
        "reviews": [
            {
                "review_id": "rev-phn-001-1",
                "author": "sample_user_2",
                "rating": 4,
                "title": "Good battery life",
                "comment": "Lasts all day with normal use.",
                "created_at": utc(2026, 10, 10, 14, 30),
            }
        ],
        "rating_summary": {"count": 1, "sum": 4},
        "created_at": utc(2026, 9, 12, 9, 0),
        "updated_at": utc(2026, 10, 10, 14, 30),
    },
    {
        "sku": "PHN-002",
        "name": "Nokia G22",
        "category_id": "smartphones",
        "brand": "Nokia",
        "price": decimal("3299.00"),
        "currency": "ZMW",
        "attributes": {
            "ram_gb": 4,
            "storage_gb": 64,
            "screen_inches": 6.5,
            "network": "4G",
            "battery_mah": 5050,
        },
        "tags": ["smartphone", "budget", "durable"],
        "variants": [
            {
                "variant_sku": "PHN-002-GRY-64",
                "options": {"color": "Grey", "storage_gb": 64},
                "price": decimal("3299.00"),
                "stock": 20,
            }
        ],
        "reviews": [],
        "rating_summary": {"count": 0, "sum": 0},
        "created_at": utc(2026, 9, 15, 11, 0),
        "updated_at": utc(2026, 9, 15, 11, 0),
    },
    {
        "sku": "TSH-001",
        "name": "Zamtex Cotton T-Shirt",
        "category_id": "t-shirts",
        "brand": "Zamtex",
        "price": decimal("249.00"),
        "currency": "ZMW",
        "attributes": {
            "material": "100% cotton",
            "fit": "regular",
            "care": "machine wash cold",
            "sleeve": "short",
        },
        "tags": ["clothing", "cotton", "unisex"],
        "variants": [
            {
                "variant_sku": "TSH-001-M-BLK",
                "options": {"size": "M", "color": "Black"},
                "price": decimal("249.00"),
                "stock": 12,
            },
            {
                "variant_sku": "TSH-001-L-WHT",
                "options": {"size": "L", "color": "White"},
                "price": decimal("249.00"),
                "stock": 9,
            },
        ],
        "reviews": [
            {
                "review_id": "rev-tsh-001-1",
                "author": "sample_user_3",
                "rating": 5,
                "title": "Comfortable fit",
                "comment": "Soft fabric and true to size.",
                "created_at": utc(2026, 10, 5, 16, 0),
            }
        ],
        "rating_summary": {"count": 1, "sum": 5},
        "created_at": utc(2026, 9, 20, 8, 30),
        "updated_at": utc(2026, 10, 5, 16, 0),
    },
    {
        "sku": "TSH-002",
        "name": "Kafue Sports Tee",
        "category_id": "t-shirts",
        "brand": "Kafue Sports",
        "price": decimal("299.00"),
        "currency": "ZMW",
        "attributes": {
            "material": "polyester blend",
            "fit": "athletic",
            "care": "machine wash cold",
            "moisture_wicking": True,
        },
        "tags": ["clothing", "sports", "breathable"],
        "variants": [
            {
                "variant_sku": "TSH-002-S-BLU",
                "options": {"size": "S", "color": "Blue"},
                "price": decimal("299.00"),
                "stock": 14,
            },
            {
                "variant_sku": "TSH-002-M-BLU",
                "options": {"size": "M", "color": "Blue"},
                "price": decimal("299.00"),
                "stock": 11,
            },
        ],
        "reviews": [],
        "rating_summary": {"count": 0, "sum": 0},
        "created_at": utc(2026, 9, 22, 9, 15),
        "updated_at": utc(2026, 9, 22, 9, 15),
    },
    {
        "sku": "GRO-001",
        "name": "Lusaka Fresh Ground Coffee",
        "category_id": "groceries",
        "brand": "Lusaka Fresh",
        "price": decimal("89.50"),
        "currency": "ZMW",
        "attributes": {
            "weight_g": 250,
            "roast": "medium",
            "form": "ground",
            "origin": "Zambia",
        },
        "tags": ["groceries", "coffee", "breakfast"],
        "variants": [
            {
                "variant_sku": "GRO-001-250",
                "options": {"pack_size": "250g"},
                "price": decimal("89.50"),
                "stock": 30,
            },
            {
                "variant_sku": "GRO-001-500",
                "options": {"pack_size": "500g"},
                "price": decimal("165.00"),
                "stock": 18,
            },
        ],
        "reviews": [
            {
                "review_id": "rev-gro-001-1",
                "author": "sample_user_4",
                "rating": 4,
                "title": "Rich aroma",
                "comment": "Good flavor for morning coffee.",
                "created_at": utc(2026, 10, 8, 7, 45),
            }
        ],
        "rating_summary": {"count": 1, "sum": 4},
        "created_at": utc(2026, 9, 25, 7, 0),
        "updated_at": utc(2026, 10, 8, 7, 45),
    },
    {
        "sku": "GRO-002",
        "name": "Golden Maize Meal 5kg",
        "category_id": "groceries",
        "brand": "Golden Harvest",
        "price": decimal("145.00"),
        "currency": "ZMW",
        "attributes": {
            "weight_kg": 5.0,
            "type": "roller meal",
            "staple": True,
            "origin": "Zambia",
        },
        "tags": ["groceries", "staple", "maize"],
        "variants": [
            {
                "variant_sku": "GRO-002-5KG",
                "options": {"pack_size": "5kg"},
                "price": decimal("145.00"),
                "stock": 40,
            }
        ],
        "reviews": [],
        "rating_summary": {"count": 0, "sum": 0},
        "created_at": utc(2026, 9, 26, 8, 0),
        "updated_at": utc(2026, 9, 26, 8, 0),
    },
]


def seed_categories(db: Database) -> tuple[int, int]:
    """Upsert categories by _id so the script can run repeatedly."""
    inserted = 0
    updated = 0
    collection = db["categories"]

    for category in CATEGORIES:
        # Replace the full document by stable _id; upsert creates it if missing.
        result = collection.replace_one({"_id": category["_id"]}, category, upsert=True)
        if result.upserted_id is not None:
            inserted += 1
        elif result.matched_count:
            updated += 1

    return inserted, updated


def seed_products(db: Database) -> tuple[int, int]:
    """Upsert products by unique SKU after verifying category references."""
    inserted = 0
    updated = 0
    category_ids = {doc["_id"] for doc in db["categories"].find({}, {"_id": 1})}
    collection = db["products"]

    for product in PRODUCTS:
        category_id = product["category_id"]
        # Guard against orphan references: products must point to known categories.
        if category_id not in category_ids:
            raise SystemExit(
                f"Cannot seed product {product['sku']}: "
                f"category_id '{category_id}' does not exist in categories"
            )

        # Replace the full document by SKU; unique index prevents duplicate SKUs.
        result = collection.replace_one({"sku": product["sku"]}, product, upsert=True)
        if result.upserted_id is not None:
            inserted += 1
        elif result.matched_count:
            updated += 1

    return inserted, updated


def main() -> None:
    db = get_db()

    try:
        db.client.admin.command("ping")
    except PyMongoError as exc:
        raise SystemExit(
            "Cannot reach MongoDB. Start it with ./scripts/run_mongo.sh "
            f"and check MONGO_URI. Details: {exc}"
        ) from exc

    cat_inserted, cat_updated = seed_categories(db)
    prod_inserted, prod_updated = seed_products(db)

    print(
        f"categories -> inserted: {cat_inserted}, updated: {cat_updated}, "
        f"total: {db['categories'].count_documents({})}"
    )
    print(
        f"products   -> inserted: {prod_inserted}, updated: {prod_updated}, "
        f"total: {db['products'].count_documents({})}"
    )


if __name__ == "__main__":
    main()
