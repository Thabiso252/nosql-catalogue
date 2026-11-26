# Data Model

## 1. Design rule

Embed what is **read together and bounded**. Reference what is **shared,
unbounded, or independently managed**.

The unit of read and write is the product page. One product page must be
retrievable without assembling six tables, and a price or stock change must be
atomic within one document.

This is a document model, not a "schema-less" model. Every collection has a
`$jsonSchema` validator.

## 2. Collections

| Collection | Purpose |
|---|---|
| `categories` | Shared category taxonomy, including parent/child relationships |
| `products` | The product aggregate: attributes, variants, reviews, tags, rating summary |

A separate `reviews` collection is deliberately **not** created yet. See the
review decision and migration path below.

## 3. Product document

```js
{
  _id: ObjectId("..."),
  sku: "LAP-001",
  name: "Lenovo ThinkPad T14",
  category_id: "laptops",
  brand: "Lenovo",
  price: Decimal128("14999.00"),
  currency: "ZMW",
  attributes: {
    ram_gb: 16,
    cpu: "Intel Core i7-1355U",
    screen_inches: 14.0,
    warranty_months: 24
  },
  tags: ["laptop", "business", "16gb"],
  variants: [
    {
      variant_sku: "LAP-001-16-512",
      options: { ram_gb: 16, storage_gb: 512 },
      price: Decimal128("14999.00"),
      stock: 7
    },
    {
      variant_sku: "LAP-001-32-1024",
      options: { ram_gb: 32, storage_gb: 1024 },
      price: Decimal128("18999.00"),
      stock: 3
    }
  ],
  reviews: [
    {
      review_id: "rev-lap-001-1",
      author: "sample_user_1",
      rating: 5,
      title: "Fast for coursework",
      comment: "Compiles large projects without slowing down.",
      created_at: ISODate("2026-10-02T09:00:00Z")
    }
  ],
  rating_summary: { count: 1, sum: 5 },
  created_at: ISODate("2026-09-01T08:00:00Z"),
  updated_at: ISODate("2026-10-02T09:00:00Z")
}
```

A clothing product uses the same top-level fields but a different
`attributes` object:

```js
{
  sku: "TSH-001",
  name: "Cotton T-Shirt",
  category_id: "t-shirts",
  brand: "Zamtex",
  price: Decimal128("249.00"),
  currency: "ZMW",
  attributes: {
    material: "100% cotton",
    fit: "regular",
    care: "machine wash cold"
  },
  tags: ["clothing", "cotton", "unisex"],
  variants: [
    {
      variant_sku: "TSH-001-M-BLK",
      options: { size: "M", color: "Black" },
      price: Decimal128("249.00"),
      stock: 12
    }
  ],
  reviews: [],
  rating_summary: { count: 0, sum: 0 }
}
```

The absence of `ram_gb` on the shirt is the point. There is no nullable column
and no EAV row.

## 4. Category document

```js
{
  _id: "laptops",
  name: "Laptops",
  parent_id: "electronics",
  description: "Portable computers"
}
```

`_id` is the slug used by `products.category_id`. A category is a shared,
hierarchical entity, so it is referenced rather than copied into every product.

Planned sample taxonomy:

```text
electronics
  laptops
  smartphones
clothing
  t-shirts
groceries
  coffee
```

Products reference the leaf category (`laptops`, `smartphones`, `t-shirts`,
`coffee`). Parent categories exist for navigation and reporting.

## 5. Embed versus reference

| Data | Decision | Why | Risk | When to change |
|---|---|---|---|---|
| `attributes` | **Embed** | Different categories need different fields; attributes are read with the product and filtered with dot notation | Schema drift if names are inconsistent | If attributes become a huge, independently queried graph, move to a separate collection |
| `variants` | **Embed** | A variant belongs to exactly one product; variants are read with the product; stock changes are atomic in one document | A product with thousands of variants would bloat the document | Move to a `variants` collection when the document approaches the 16MB limit or variants need independent pagination |
| `reviews` | **Embed for the prototype** | Reviews are displayed with the product; adding a review and updating the summary can be one atomic update; sample data is small | Reviews are unbounded; a hot product could grow the document and cause write amplification | Enforce a small embedded cap in CRUD; move full review history to a `reviews` collection keyed by `product_id` when the cap is exceeded or pagination is needed |
| `rating_summary` | **Embed as derived data** | Avoids re-aggregating every review on every product read; `count` and `sum` can be updated atomically with `$inc` | Duplication; if a review is edited or removed, the summary must be corrected | If reviews move out, maintain the summary with a transaction or a recomputation job and document the consistency window |
| `category_id` | **Reference** | Categories are shared across products, have parent/child structure, and are renamed once, not once per product | No foreign key; an orphan `category_id` is possible | Add a `brands`/`suppliers` reference if those become real entities with contacts |
| `brand` | **Embed as a string** | For this sample, a brand is only a label; no brand entity is queried or managed | Cannot store brand address/contact consistently | Create a `brands` collection and replace `brand` with `brand_id` |
| `tags` | **Embed as an array** | Small, bounded, read with the product, and searchable with a multikey index | Uncontrolled tag vocabulary | Enforce a controlled tag list in application code |

### Review decision in plain terms

Embedding reviews is safe only because the prototype bounds them. A production
catalogue cannot assume that. The migration path is:

1. Create `reviews(product_id, review_id, author, rating, comment, created_at)`.
2. Keep `rating_summary` on the product.
3. Add a review: insert into `reviews` and update `rating_summary`.
4. Because those are two documents, use a transaction or accept a short
   inconsistency window and reconcile.

That is exactly the trade-off the presentation must state honestly.

## 6. Validation

`scripts/setup_db.py` applies `$jsonSchema` validators with:

- `validationLevel: "strict"` — inserts and updates are checked.
- `validationAction: "error"` — invalid writes are rejected, not warned.

What the validators enforce:

- Required top-level product fields.
- `sku` and `variant_sku` match `^[A-Z0-9-]+$`.
- `price` and variant prices are `Decimal128` and non-negative.
- `stock` is an integer and non-negative.
- `rating` is an integer from 1 to 5.
- `reviews`, `variants`, `tags`, and `attributes` have the correct container
  types.
- `attributes` and variant `options` are objects with at least one property.
- Unknown top-level fields are rejected (`additionalProperties: false`).

What the validators **cannot** enforce, and where the application must act:

- `sku` uniqueness — a unique index does this in step 5.
- `category_id` existence — CRUD must check `categories` before inserting.
- `rating_summary.count` and `sum` matching the actual reviews — CRUD must
  update them atomically with the review change.
- Unique `review_id` inside a product — CRUD must check before `$push`.
- A maximum number of embedded reviews — CRUD must enforce the policy cap.
- Cross-document consistency — MongoDB has no foreign keys.

## 7. Money and dates

- Money is `Decimal128`, not `float`. Binary floating point cannot represent
  every decimal amount exactly, which is unacceptable for prices.
- Dates are stored as BSON dates in UTC. The demo can display them in local
  time without changing storage.
- Currency is a three-letter uppercase code; the sample uses `ZMW`.

## 8. Access patterns and planned indexes

These are the queries the model must support. Indexes are created in step 5,
after the CRUD and aggregation queries exist.

| Access pattern | Relevant field |
|---|---|
| Find one product by SKU | `sku` |
| List products in a category | `category_id` |
| Filter laptops by RAM | `attributes.ram_gb` |
| Find variants in stock | `variants.stock` |
| Filter by tag | `tags` |
| Search product names | `name` (text index, if used) |
| Compute average rating | `rating_summary` or aggregation over `reviews` |
| Show category name with a product | `$lookup` from `products.category_id` to `categories._id` |

## 9. What would break if done differently

- **Embedding categories in every product:** renaming a category becomes a
  multi-document update; one missed document leaves inconsistent labels. The
  same category data is duplicated many times.
- **Referencing variants:** every product read needs a second query or a
  `$lookup`; a stock update and product update are no longer atomic. This is
  worth it only when variants are huge or independently managed.
- **Embedding reviews without a bound:** the document grows without limit,
  eventually hits the 16MB BSON limit, and every review append rewrites a
  larger document and its indexes. The hot product becomes a contention point.
- **No validation:** fields drift (`ram_gb` vs `ramGb` vs `memory_gb`), numbers
  arrive as strings, and queries silently miss data. Validation is the
  guardrail that makes flexibility safe.
- **`float` for money:** rounding errors appear in totals and comparisons.
- **Using `sku` as `_id`:** SKUs can be corrected or reused; `_id` should be
  stable. A unique index on `sku` gives uniqueness without making it the
  identity.
- **No `rating_summary`:** every product listing recomputes ratings with an
  aggregation, which is more expensive as reviews grow.
- **`rating_summary` without an update rule:** the displayed average drifts
  away from the actual reviews. The summary is only useful if it is maintained.
