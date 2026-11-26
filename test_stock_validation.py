
from src.catalogue import update_variant_stock

# We use None for db because validation should fail or pass
# before the function attempts to access MongoDB.
TEST_DB = None

tests = [
    ("empty product SKU", {"product_sku": "", "variant_sku": "LAP-001-16GB", "quantity": 3}, ValueError),
    ("whitespace variant SKU", {"product_sku": "LAP-001", "variant_sku": "   ", "quantity": 3}, ValueError),
    ("string quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": "5"}, TypeError),
    ("boolean quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": True}, TypeError),
    ("float quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": 2.5}, TypeError),
    ("zero quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": 0}, ValueError),
    ("negative quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": -3}, ValueError),
    ("valid quantity", {"product_sku": "LAP-001", "variant_sku": "LAP-001-16GB", "quantity": 3}, None),
]

for name, inputs, expected_exception in tests:
    try:
        update_variant_stock(TEST_DB, **inputs)
    except (TypeError, ValueError) as error:
        if expected_exception is type(error):
            print(f"PASS: {name} -> {type(error).__name__}")
        else:
            print(f"FAIL: {name} -> expected {expected_exception}, got {type(error).__name__}")
    else:
        if expected_exception is None:
            print(f"PASS: {name} -> validation passed")
        else:
            print(f"FAIL: {name} -> expected {expected_exception.__name__}, but no exception was raised")
