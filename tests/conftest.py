"""Shared test configuration."""

import os

from hypothesis import settings

# Draw figures without a display.
os.environ["MPLBACKEND"] = "Agg"

# Simulating circuits takes a variable amount of time, so per-example deadlines would
# make the tests flaky.
settings.register_profile("qla", deadline=None, max_examples=50)
settings.load_profile("qla")
