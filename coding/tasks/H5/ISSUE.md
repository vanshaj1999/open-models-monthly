# Duplicate invoices are wrong when timestamps have offsets

We import invoice exports where timestamps mix `Z`, `+02:00` and plain local
times. Rows for the same moment are both kept, while rows an hour apart lose one.

Concretely, `2024-03-01T12:00:00+00:00` and `2024-03-01T13:00:00+01:00` are the
same instant but both import. Meanwhile `2024-03-01T12:00:00+00:00` and
`2024-03-01T12:00:00+01:00` are different instants, yet the second is dropped.

Amounts have the same problem: `1,000.50` and `1000.5` are treated as different.
A timestamp without an offset should be read as UTC, and equal moments should
compare equal however they were written.
