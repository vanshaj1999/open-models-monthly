# Loop values bleed between nested loops

Our invoice template walks rows and then cells, and the outer row value is lost
once the inner loop finishes. With `x` from `[1, 2]` and an inner `x` from
`["a", "b"]`, `{% for x in outer %}{% for x in inner %}{{ x }}{% endfor %}{{ x }};{% endfor %}`
prints `abb;abb;` where we expect `ab1;ab2;`.

We also pass `x` into the template as `outer`; after a loop that uses `x` the
original value is replaced by the last item. A loop over a list containing `0`,
an empty string or `false` stops with "undefined variable" instead.

Loop variables should stay local, and every bound value should be readable.
