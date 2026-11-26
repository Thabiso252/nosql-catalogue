"""Create the catalogue collections and attach validation rules."""

from typing import Any

from pymongo.database import Database
from pymongo.errors import PyMongoError

from src.db import get_db

CATEGORY_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["name", "parent_id"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "string"},
            "name": {"bsonType": "string", "minLength": 1, "maxLength": 80},
            "parent_id": {"bsonType": ["string", "null"]},
            "description": {"bsonType": "string", "maxLength": 300},
        },
    }
}

PRODUCT_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "sku",
            "name",
            "category_id",
            "brand",
            "price",
            "currency",
            "attributes",
            "tags",
            "variants",
            "reviews",
            "rating_summary",
            "created_at",
            "updated_at",
        ],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "objectId"},
            "sku": {"bsonType": "string", "pattern": "^[A-Z0-9-]+$"},
            "name": {"bsonType": "string", "minLength": 1, "maxLength": 200},
            "category_id": {"bsonType": "string", "minLength": 1},
            "brand": {"bsonType": "string", "minLength": 1, "maxLength": 80},
            "price": {"bsonType": "decimal", "minimum": 0},
            "currency": {"bsonType": "string", "pattern": "^[A-Z]{3}$"},
            "attributes": {
                "bsonType": "object",
                "minProperties": 1,
                "additionalProperties": {
                    "bsonType": [
                        "string",
                        "int",
                        "long",
                        "double",
                        "decimal",
                        "bool",
                        "array",
                        "object",
                    ]
                },
            },
            "tags": {
                "bsonType": "array",
                "uniqueItems": True,
                "items": {"bsonType": "string", "minLength": 1},
            },
            "variants": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": "object",
                    "required": ["variant_sku", "options", "price", "stock"],
                    "additionalProperties": False,
                    "properties": {
                        "variant_sku": {
                            "bsonType": "string",
                            "pattern": "^[A-Z0-9-]+$",
                        },
                        "options": {
                            "bsonType": "object",
                            "minProperties": 1,
                            "additionalProperties": {
                                "bsonType": [
                                    "string",
                                    "int",
                                    "long",
                                    "double",
                                    "bool",
                                ]
                            },
                        },
                        "price": {"bsonType": "decimal", "minimum": 0},
                        "stock": {"bsonType": "int", "minimum": 0},
                    },
                },
            },
            "reviews": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "required": [
                        "review_id",
                        "author",
                        "rating",
                        "comment",
                        "created_at",
                    ],
                    "additionalProperties": False,
                    "properties": {
                        "review_id": {"bsonType": "string", "minLength": 1},
                        "author": {
                            "bsonType": "string",
                            "minLength": 1,
                            "maxLength": 80,
                        },
                        "rating": {
                            "bsonType": "int",
                            "minimum": 1,
                            "maximum": 5,
                        },
                        "title": {"bsonType": "string", "maxLength": 120},
                        "comment": {
                            "bsonType": "string",
                            "minLength": 1,
                            "maxLength": 1000,
                        },
                        "created_at": {"bsonType": "date"},
                    },
                },
            },
            "rating_summary": {
                "bsonType": "object",
                "required": ["count", "sum"],
                "additionalProperties": False,
                "properties": {
                    "count": {"bsonType": "int", "minimum": 0},
                    "sum": {"bsonType": "int", "minimum": 0},
                },
            },
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COLLECTION_OPTIONS: dict[str, Any] = {
    "validationLevel": "strict",
    "validationAction": "error",
}

PRODUCT_INDEXES: list[dict[str, Any]] = [
    {"keys": [("sku", 1)], "unique": True, "name": "uq_products_sku"},
    {"keys": [("category_id", 1)], "name": "idx_products_category_id"},
    {"keys": [("price", 1)], "name": "idx_products_price"},
]


def ensure_collection(
    db: Database, name: str, validator: dict[str, Any]
) -> None:
    """Create a collection, or update its validator if it already exists."""
    options = {"validator": validator, **COLLECTION_OPTIONS}

    if name in db.list_collection_names():
        db.command("collMod", name, **options)
        print(f"updated validation for {name}")
    else:
        db.create_collection(name, **options)
        print(f"created {name}")


def ensure_product_indexes(db: Database) -> None:
    """Create product indexes; safe to run repeatedly with fixed names."""
    collection = db["products"]
    for index in PRODUCT_INDEXES:
        collection.create_index(
            index["keys"],
            unique=index.get("unique", False),
            name=index["name"],
        )
        print(f"ensured index {index['name']} on products")


def main() -> None:
    db = get_db()

    try:
        db.client.admin.command("ping")
    except PyMongoError as exc:
        raise SystemExit(
            "Cannot reach MongoDB. Start it with ./scripts/run_mongo.sh "
            f"and check MONGO_URI. Details: {exc}"
        ) from exc

    ensure_collection(db, "categories", CATEGORY_VALIDATOR)
    ensure_collection(db, "products", PRODUCT_VALIDATOR)
    ensure_product_indexes(db)

    print(f"connected to database: {db.name}")
    print(f"collections: {', '.join(sorted(db.list_collection_names()))}")


if __name__ == "__main__":
    main()
