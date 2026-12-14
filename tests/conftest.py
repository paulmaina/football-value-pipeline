"""pytest settings for the suite (no ini file, so the FotMob collector's own pytest runs keep their rootdir)."""


def pytest_configure(config):
    config.addinivalue_line('markers', 'slow: a heavy real-data replay; CI runs these in their own job (tests/slow.py)')
