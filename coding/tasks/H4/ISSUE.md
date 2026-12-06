# Requests are throttled after an idle period

Our crawler makes about one request per second. After a quiet spell it should
have a full burst available, but it gets stopped early.

A bucket set to 4 tokens per second with room for 10 starts full. We drain it,
wait 1.3 seconds, and it reports 5.0 tokens instead of the 5.2 we earned. After
spending 5 tokens and waiting 0.2 seconds, the next request is refused.

With a fake clock the wrapper sees an empty bucket as full, so instead of
sleeping the needed 0.25 seconds it sends immediately or gives up. Refill should
use the clock we supplied and keep the fraction of a token that accumulated.
