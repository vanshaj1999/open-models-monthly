# Refunds do not add up on split orders

Our store records partial refunds against an order. The refund tool shows one
amount and our finance export shows another.

A 100.00 USD order has three lines: 33.33, 33.33 and 33.34. We refund 10.01 of
it. The customer receives 10.02, and the order then reports 89.98 available to
refund. Refunding the remaining 89.99 is rejected for exceeding the balance.

The same happens on a 1,000 JPY order split three ways and on a BHD order that
uses a third decimal. Every partial refund should move exactly the requested
amount, and the line refunds should sum to it.
