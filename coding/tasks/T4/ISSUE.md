# Cached entries never expire after they are read

We cache access tokens with the cache in this package and set a 10 second TTL.
Our first version worked: a token untouched for 10 seconds was gone.

Since we added a read before every request, old tokens keep coming back. A
token written at the start of a request is still returned 15 seconds later, as
long as something read it in between.

We expected the 10 seconds to count from the write, not from the last read.
