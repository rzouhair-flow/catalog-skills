# Request a read-only catalog database export

1. Ask the database owner for a read-only role limited to the approved products.
2. Map the placeholder view and columns below to the approved export. Bind the maker as a parameter.
3. Save only the needed rows under ignored local storage. Keep connection details private.
4. Compare row counts with the owner's total. Stop on a mismatch or unknown scope.

```sql
SELECT item_key AS product_id, maker_name AS manufacturer, item_code AS sku,
       item_name AS product_name, page_link AS product_url
FROM example_active_items
WHERE maker_name = :maker_name
```

Without access, use an approved CSV with the same five headings. Missing data stays unknown.
