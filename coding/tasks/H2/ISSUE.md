# Settings from one load show up in the next

Our test process loads settings once with a config file, then later with no
file at all. The second load still has the first file's plugins, plain-text
accept header, longer timeout and beta list.

Environment variables give us a related surprise. The file says the plugins
are `metrics`; when the environment supplies `sentry`, we get both instead of
just `sentry`.

A load should start from the defaults every time. A list from a later layer
should replace the earlier one, and two loads should match separate processes.
