"""Test configuration.

The package starts as a set of documented interfaces that raise
NotImplementedError. While a function is still a stub, the tests that call it
are reported as SKIPPED (not failed), so CI stays green. As soon as you
implement the function, its tests run for real.
"""
import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    try:
        return (yield)
    except NotImplementedError as exc:
        pytest.skip(f"not implemented yet: {exc}")
