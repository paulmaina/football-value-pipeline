"""Run regression checks independently of personal bookmaker configuration."""
import argparse
from pathlib import Path
import unittest
from unittest.mock import patch
import quote_policy


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-self-test', action='store_true')
    args = parser.parse_args(argv)
    repo = Path(__file__).resolve().parent
    import research_no_loss_live
    # C6S2 held at C6, as tests/__init__.py holds it (a missing switch file reads as C6).
    with patch.object(quote_policy, 'CONFIG', repo/'tests'/'offline_quote_policy.json'), \
            patch.object(research_no_loss_live, 'CONFIG', repo/'tests'/'research_config.offline-absent.json'):
        if args.model_self_test:
            from football_value_pipeline_v2_standalone import self_test
            self_test()
            return 0
        suite = unittest.defaultTestLoader.discover(str(repo/'tests'))
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
