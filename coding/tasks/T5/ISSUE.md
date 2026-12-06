# Task runner silently accepts a circular dependency

We run our build steps through this package. Our normal chain of setup,
build, test and ship works fine.

Yesterday two steps accidentally depended on each other and the runner did not
complain: it picked an order and ran both, plus the step that depended on them,
even though neither could come first. The pair was not our first step.

We expected an error before anything ran, wherever the cycle sits.
