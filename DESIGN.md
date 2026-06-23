# DESIGN DOCUMENT

## 1. Database Design Decisions

- Product:
  Stores catalog information like SKU, name, price.
  SKU is unique to ensure no duplication.

- Inventory:
  One-to-One relationship with Product.
  Ensures each product has exactly one stock record.

- Dealer:
  Represents customers placing orders.

- Order:
  Stores order lifecycle and status.
  Status flow: DRAFT → CONFIRMED → DELIVERED

- OrderItem:
  Stores product-level breakdown with quantity and price snapshot.

---

## 2. on_delete Strategy

- Product → PROTECT
  Prevent accidental deletion of products used in orders.

- Dealer → PROTECT
  Prevent deletion if historical orders exist.

- Inventory → linked to Product with PROTECT for data safety.

- OrderItem → CASCADE
  If order is deleted, items should also be removed.

---

## 3. Concurrency Handling

- Used `transaction.atomic()`
- Used `select_for_update()` on Inventory rows
- Prevents race condition when multiple orders reduce stock
- Ensures no overselling occurs

---

## 4. Channel Sync Strategy

- Match products using SKU first, then external_id
- If product exists → update fields
- If not → create new product
- Inventory is created only for new products
- Sync is idempotent (safe to run multiple times)

---

## 5. Assumptions

- Price snapshot stored at order item level
- Inventory is always single per product
- No multi-warehouse support

---

## 6. Future Improvements

- Add authentication (JWT)
- Add audit logs for inventory changes
- Add pagination and filtering
- Add unit tests