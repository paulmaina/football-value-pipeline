"""@slow: the heavy real-data replays (archived runs rebuilt, saved readable files reformatted, the committed FotMob
store re-exported). CI runs them in their own job, beside the rest of the suite (pipeline-self-test.yml:
``pytest -m slow`` and ``pytest -m "not slow"``). A plain ``pytest tests``, ``python run_offline_tests.py`` and unittest
run every test, slow ones included.

The decorator is pytest's ``slow`` mark (registered in tests/conftest.py), on a TestCase class or a test method; without
pytest installed it changes nothing, so the unittest runners never need it.
"""
try:
    import pytest
except ImportError:  # pragma: no cover - the dev requirements install pytest
    def slow(obj):
        return obj
else:
    slow = pytest.mark.slow
