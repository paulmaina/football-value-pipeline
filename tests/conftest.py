"""pytest settings for the suite (no ini file, so the FotMob collector's own pytest runs keep their rootdir)."""
import pytest

# Test files that share module-level cached harness runs on the real history (tests/european_locked_run.py,
# tests/epl_research_rows.py). Under pytest-xdist's --dist loadfile they are scheduled as one unit, so one worker builds
# each shared run once, as the serial unittest suite does; spread over workers, every worker rebuilt it.
SHARED_HARNESS_RUNS = frozenset({
    'test_c9_forward_holdout.py', 'test_european_backtest.py', 'test_european_candidates.py',
    'test_forward_holdout_2.py', 'test_research_c8_variants.py', 'test_research_low_score.py',
    'test_research_low_score_sharpen.py', 'test_research_rate_calibration.py', 'test_research_sharpen.py',
})


def pytest_configure(config):
    config.addinivalue_line('markers', 'slow: a heavy real-data replay; CI runs these in their own job (tests/slow.py)')


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_make_scheduler(config, log):
    if config.getoption('dist', None) != 'loadfile':
        return None
    from xdist.scheduler import LoadFileScheduling

    class SharedRunScheduling(LoadFileScheduling):
        def _split_scope(self, nodeid):
            path = nodeid.split('::', 1)[0]
            return 'shared-harness-runs' if path.replace('\\', '/').rsplit('/', 1)[-1] in SHARED_HARNESS_RUNS else path

    return SharedRunScheduling(config, log)
