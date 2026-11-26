"""Catalogue queries for the products collection."""

from typing import Any

from bson import ObjectId
from pymongo.database import Database
from pymongo.errors import BulkWriteError, DuplicateKeyError, WriteError

ALLOWED_SORT_FIELDS = {"name", "price", "sku", "brand", "category_id"}

# Projection for catalogue listings: show summary fields, omit heavy nested data.
LISTING_PROJECTION: dict[str, int] = {
    "_id": 0,
    "sku": 1,
    "name": 1,
    "category_id": 1,
    "brand": 1,
    "price": 1,
    "currency": 1,
    "tags": 1,
    "rating_summary": 1,
}


def _require_non_empty_str(value: Any, field_name: str) -> str:
    """Validate that a value is a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value


def _normalize_direction(direction: Any) -> int:
    """Convert a sort direction to MongoDB's 1 (ascending) or -1 (descending)."""
    if isinstance(direction, bool):
        raise ValueError("direction must be 1, -1, 'asc', or 'desc'")
    if direction in (1, "asc", "ascending"):
        return 1
    if direction in (-1, "desc", "descending"):
        return -1
    raise ValueError("direction must be 1, -1, 'asc', or 'desc'")


def get_product_by_sku(db: Database, sku: str) -> dict[str, Any] | None:
    """Retrieve a single product document by its SKU.

    Uses find_one() for an exact match on the uniquely indexed sku field.
    Returns the full product document, or None if no product matches.
    """
    sku = _require_non_empty_str(sku, "sku")
    return db["products"].find_one({"sku": sku})


def get_products_by_category(db: Database, category_id: str) -> list[dict[str, Any]]:
    """Retrieve all products that belong to a category.

    Uses find() with a filter on category_id (a string slug such as
    "laptops" or "smartphones"). Returns a list of full product documents.
    """
    category_id = _require_non_empty_str(category_id, "category_id")
    cursor = db["products"].find({"category_id": category_id})
    return list(cursor)


def list_products(
    db: Database,
    category_id: str | None = None,
    sort_by: str = "name",
    direction: int | str = 1,
    page: int = 1,
    page_size: int = 10,
) -> list[dict[str, Any]]:
    """Return a paginated, sorted catalogue listing of products.

    Supports optional category filtering, sorting on an allowed field, and a
    projection that keeps listings compact. Prices remain BSON Decimal128 values.
    """
    if category_id is not None:
        category_id = _require_non_empty_str(category_id, "category_id")

    if not isinstance(sort_by, str) or sort_by not in ALLOWED_SORT_FIELDS:
        allowed = ", ".join(sorted(ALLOWED_SORT_FIELDS))
        raise ValueError(f"sort_by must be one of: {allowed}")

    sort_direction = _normalize_direction(direction)

    if isinstance(page, bool) or not isinstance(page, int) or page < 1:
        raise ValueError("page must be an integer >= 1")
    if (
        isinstance(page_size, bool)
        or not isinstance(page_size, int)
        or page_size < 1
        or page_size > 100
    ):
        raise ValueError("page_size must be an integer between 1 and 100")

    query_filter: dict[str, Any] = {}
    if category_id is not None:
        query_filter["category_id"] = category_id

    skip = (page - 1) * page_size
    cursor = (
        db["products"]
        .find(query_filter, LISTING_PROJECTION)
        .sort(sort_by, sort_direction)
        .skip(skip)
        .limit(page_size)
    )
    return list(cursor)


def add_product(db: Database, product: dict[str, Any]) -> ObjectId:
    """Insert one product document and return its inserted _id.

    Validates basic input type, then delegates document structure checks to the
    database JSON Schema validator. Raises ValueError for duplicate SKU or
    validation failures, and re-raises unexpected database errors.
    """
    if not isinstance(product, dict):
        raise TypeError("product must be a dict")

    try:
        result = db["products"].insert_one(product)
        return result.inserted_id
    except DuplicateKeyError as exc:
        raise ValueError("Duplicate SKU: a product with this SKU already exists") from exc
    except WriteError as exc:
        if exc.code == 121:
            raise ValueError("Document validation failed for the supplied product") from exc
        raise


def add_products(db: Database, products: list[dict[str, Any]]) -> dict[str, Any]:
    """Insert multiple product documents and return a structured result.

    Validates input types, rejects an empty list, preserves existing _id values,
    and generates ObjectIds for documents missing them so IDs are known even if
    insert_many() raises BulkWriteError. Inserts with ordered=True and reports
    inserted, failed, and skipped documents without hiding unexpected errors.
    """
    if not isinstance(products, list):
        raise TypeError("products must be a list of dicts")
    if not products:
        raise ValueError("products must not be an empty list")
    if not all(isinstance(item, dict) for item in products):
        raise TypeError("each product must be a dict")

    prepared_products = [dict(product) for product in products]

    for product in prepared_products:
        if "_id" not in product:
            product["_id"] = ObjectId()

    try:
        db["products"].insert_many(prepared_products, ordered=True)
        inserted = [
            {"index": i, "sku": p.get("sku"), "inserted_id": p["_id"]}
            for i, p in enumerate(prepared_products)
        ]
        return {
            "status": "success",
            "inserted": inserted,
            "failed": [],
            "skipped": [],
            "uncertain": False,
        }
    except BulkWriteError as exc:
        details = exc.details or {}

        def bulk_error(message: str) -> BulkWriteError:
            error = BulkWriteError(details)
            error.args = (message,)
            return error

        write_errors = details.get("writeErrors", [])
        write_concern_errors = details.get("writeConcernErrors", [])

        if not write_errors:
            raise bulk_error(f"Bulk insert outcome uncertain: {exc}") from exc

        if not isinstance(write_errors, list):
            raise bulk_error(
                "Unreliable BulkWriteError details: writeErrors must be a list"
            ) from exc

        if len(write_errors) != 1:
            raise bulk_error(
                "Multiple write errors reported for ordered insert; batch not classified"
            ) from exc

        error = write_errors[0]
        if not isinstance(error, dict):
            raise bulk_error(
                "Unreliable BulkWriteError writeErrors entry is not a dict"
            ) from exc

        first_failed_index = error.get("index")
        if (
            isinstance(first_failed_index, bool)
            or not isinstance(first_failed_index, int)
            or first_failed_index < 0
            or first_failed_index >= len(prepared_products)
        ):
            raise bulk_error(
                f"Unreliable BulkWriteError writeErrors index: {first_failed_index}"
            ) from exc

        n_inserted = details.get("nInserted")
        if isinstance(n_inserted, int) and not isinstance(n_inserted, bool):
            if n_inserted != first_failed_index:
                raise bulk_error(
                    "Inconsistent ordered insert result: "
                    f"nInserted={n_inserted}, expected before first failure={first_failed_index}"
                ) from exc

        if write_concern_errors:
            raise bulk_error(
                "Bulk insert had document errors and write concern errors; "
                "acknowledgement outcome is uncertain"
            ) from exc

        inserted = [
            {
                "index": i,
                "sku": prepared_products[i].get("sku"),
                "inserted_id": prepared_products[i]["_id"],
            }
            for i in range(first_failed_index)
        ]
        failed = [
            {
                "index": first_failed_index,
                "sku": prepared_products[first_failed_index].get("sku"),
                "code": error.get("code"),
                "message": error.get("errmsg", ""),
            }
        ]
        skipped = [
            {"index": i, "sku": prepared_products[i].get("sku")}
            for i in range(first_failed_index + 1, len(prepared_products))
        ]

        status = "partial_failure" if inserted else "failure"
        return {
            "status": status,
            "inserted": inserted,
            "failed": failed,
            "skipped": skipped,
            "uncertain": False,
        }


def update_variant_stock(
    db: Database,
    product_sku: str,
    variant_sku: str,
    quantity: int,
) -> dict[str, Any]:
    """Reduce a variant's stock by quantity, ensuring enough units exist.

    Atomically decrements the stock of the specified variant only if it has at
    least `quantity` units available. Raises ValueError if the product or
    variant does not exist, or if the variant has insufficient stock.
    """
    product_sku = _require_non_empty_str(product_sku, "product_sku")
    variant_sku = _require_non_empty_str(variant_sku, "variant_sku")

    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError("quantity must be an integer")
    if quantity <= 0:
        raise ValueError("quantity must be greater than zero")

    result = db["products"].update_one(
        {
            "sku": product_sku,
            "variants": {
                "$elemMatch": {"variant_sku": variant_sku, "stock": {"$gte": quantity}}
            },
        },
        {"$inc": {"variants.$.stock": -quantity}},
    )

    if result.matched_count == 1:
        return {
            "status": "success",
            "product_sku": product_sku,
            "variant_sku": variant_sku,
            "quantity_reduced": quantity,
            "modified_count": result.modified_count,
        }

    # matched_count == 0 is ambiguous: distinguish "not found" from "insufficient stock".
    product = db["products"].find_one(
        {"sku": product_sku}, {"_id": 0, "variants": 1}
    )
    if product is None:
        raise ValueError(f"Product not found: {product_sku}")

    variants = product.get("variants") or []
    matching_variant = next(
        (v for v in variants if isinstance(v, dict) and v.get("variant_sku") == variant_sku),
        None,
    )
    if matching_variant is None:
        raise ValueError(f"Variant not found: {variant_sku} (product {product_sku})")

    available = matching_variant.get("stock", 0)
    raise ValueError(
        f"Insufficient stock for variant {variant_sku}: "
        f"requested {quantity}, available {available}"
    )

def delete_product(db: Database, sku: str) -> dict[str, Any]:
    """Delete one product using its unique SKU."""

    sku = _require_non_empty_str(sku, "sku")

    result = db["products"].delete_one({"sku": sku})

    if result.deleted_count == 0:
        raise ValueError(f"Product not found: {sku}")

    return {
        "status": "success",
        "sku": sku,
        "deleted_count": result.deleted_count,
    }
