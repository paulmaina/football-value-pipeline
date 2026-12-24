"""Start-up hook of the season rehearsal: put this folder first on PYTHONPATH and every Python process of the copy
runs at the rehearsal's time and on the rehearsal's internet.

REHEARSAL_SHIFT   seconds added to the computer's clock (datetime, date, time.time, pandas; git commit dates too)
REHEARSAL_WORLD   the invented world (world.py) that answers every web request
REHEARSAL_LOG     one line per request: time, source, address without its query, answer

Nothing here changes the pipeline's code: it replaces the clock and the network under it. A real connection cannot
be opened: socket.connect raises.
"""
import os
import sys

if os.environ.get('REHEARSAL_SHIFT'):
    import datetime as _dt
    import socket
    import subprocess
    import time as _time

    SHIFT = float(os.environ['REHEARSAL_SHIFT'])
    REAL_DATETIME, REAL_DATE, REAL_TIME = _dt.datetime, _dt.date, _time.time

    # --- no real network ------------------------------------------------------------------------------------------
    def _refuse(self, address, *args, **kwargs):
        raise ConnectionRefusedError(f'rehearsal: no real connection ({address!r})')

    socket.socket.connect = _refuse
    socket.socket.connect_ex = _refuse
    socket.getaddrinfo = lambda host, *args, **kwargs: _refuse(None, host)

    # --- the clock ------------------------------------------------------------------------------------------------
    try:
        import pandas as pd  # first, so pandas keeps the real classes inside
    except ImportError:
        pd = None

    class _DateMeta(type):
        def __instancecheck__(cls, value):
            return isinstance(value, REAL_DATE)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, REAL_DATE)

    class _DatetimeMeta(type):
        def __instancecheck__(cls, value):
            return isinstance(value, REAL_DATETIME)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, REAL_DATETIME)

    class date(REAL_DATE, metaclass=_DateMeta):
        @classmethod
        def today(cls):
            return REAL_DATETIME.fromtimestamp(REAL_TIME() + SHIFT).date()

    class datetime(REAL_DATETIME, metaclass=_DatetimeMeta):
        @classmethod
        def now(cls, tz=None):
            return REAL_DATETIME.fromtimestamp(REAL_TIME() + SHIFT, tz)

        @classmethod
        def utcnow(cls):
            return REAL_DATETIME.fromtimestamp(REAL_TIME() + SHIFT, _dt.timezone.utc).replace(tzinfo=None)

        @classmethod
        def today(cls):
            return cls.now()

    _dt.datetime, _dt.date = datetime, date
    _time.time = lambda: REAL_TIME() + SHIFT

    if pd is not None:
        def _now(cls, tz=None):
            stamp = pd.Timestamp(REAL_DATETIME.fromtimestamp(REAL_TIME() + SHIFT, _dt.timezone.utc))
            return stamp.tz_convert(tz) if tz is not None else stamp.tz_localize(None)
        pd.Timestamp.now = classmethod(_now)
        pd.Timestamp.today = classmethod(_now)
        pd.Timestamp.utcnow = classmethod(lambda cls: _now(cls, 'UTC'))

    # git writes commit dates from its own clock: give it the rehearsal's.
    _popen = subprocess.Popen.__init__

    def _popen_init(self, *args, **kwargs):
        stamp = str(int(REAL_TIME() + SHIFT)) + ' +0000'
        for name in ('GIT_AUTHOR_DATE', 'GIT_COMMITTER_DATE'):
            os.environ[name] = stamp
            if isinstance(kwargs.get('env'), dict):
                kwargs['env'] = {**kwargs['env'], name: stamp}
        _popen(self, *args, **kwargs)

    subprocess.Popen.__init__ = _popen_init

    # --- the internet --------------------------------------------------------------------------------------------
    if os.environ.get('REHEARSAL_WORLD'):
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
        import urllib.request
        import fake_web
        urllib.request.urlopen = fake_web.urlopen
        try:
            import requests
        except ImportError:
            requests = None
        if requests is not None:
            requests.sessions.Session.request = fake_web.session_request
