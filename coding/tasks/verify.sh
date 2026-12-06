#!/usr/bin/env bash
# Verify every task: visible tests pass on the buggy repo, the hidden tests
# fail on it, and the reference patch makes both suites pass.
#
# Each repo is copied to a scratch directory first, so nothing here mutates
# the task folders. The reference patches use paths of the form `a/repo/...`
# and are applied with `patch -p1` from the scratch directory that holds
# the copied `repo/`.

set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
PYTEST=(uv run --no-project --with pytest python -m pytest -q)
REASON=""

check_task() {
    local task="$1"
    local src="$HERE/$task"
    local work

    work="$(mktemp -d "${TMPDIR:-/tmp}/taskcheck.XXXXXX")"

    if [ ! -d "$src/repo" ] || [ ! -f "$src/hidden/test_hidden.py" ] || [ ! -f "$src/reference.patch" ]; then
        REASON="missing repo, hidden test or reference patch"
        rm -rf "$work"
        return 1
    fi

    cp -R "$src/repo" "$work/repo"

    # 1. Visible tests pass on the buggy code.
    if ! (cd "$work" && "${PYTEST[@]}" "$work/repo/tests/test_basic.py" >"$work/visible-before.log" 2>&1); then
        REASON="visible tests do not pass on the buggy repo"
        rm -rf "$work"
        return 1
    fi

    # 2. Hidden tests fail on the buggy code.
    cp "$src/hidden/test_hidden.py" "$work/repo/tests/test_hidden.py"
    if (cd "$work" && "${PYTEST[@]}" "$work/repo/tests/test_hidden.py" >"$work/hidden-before.log" 2>&1); then
        REASON="hidden tests pass on the buggy repo"
        rm -rf "$work"
        return 1
    fi

    # 3. The reference patch applies and both suites pass.
    if ! (cd "$work" && patch -p1 --batch --forward <"$src/reference.patch" >"$work/patch.log" 2>&1); then
        REASON="reference.patch does not apply"
        rm -rf "$work"
        return 1
    fi
    if ! (cd "$work" && "${PYTEST[@]}" "$work/repo/tests" >"$work/all-after.log" 2>&1); then
        REASON="visible or hidden tests fail after the patch"
        rm -rf "$work"
        return 1
    fi

    rm -rf "$work"
    return 0
}

failed=0
for task in T1 T2 T3 T4 T5; do
    if check_task "$task"; then
        echo "$task ok"
    else
        echo "$task FAIL: $REASON"
        failed=$((failed + 1))
    fi
done
exit "$failed"
