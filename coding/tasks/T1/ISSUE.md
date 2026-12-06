# Catalog export repeats rows

We dump our product list to a spreadsheet from this package. The list has 9
products and we pull them 3 at a time.

The dump has 12 rows: products 1 to 9, then 7, 8 and 9 again. With 10 products
everything looked fine, so it seems to happen when the total divides evenly by
the page size.

We expected each product exactly once, in order, for any total and page size.
