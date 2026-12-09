"""Generated data keeps its exact bytes in every checkout (line endings and status-only commits, 3 Dec 2026).

.gitattributes marks every committed generated file -text (or, for a few LF-normalised paths, text eol=lf), so git
never converts its line endings: a Windows checkout with core.autocrlf true holds the bytes a writer wrote, a hash
recorded at write time verifies on Windows and Linux, and rewriting a file with the bytes it already had leaves
`git status` clean. The bytes tests set core.autocrlf true in their repository, so the Ubuntu job proves the Windows
behaviour too, and the Windows job proves it with the runner's own git and its CRLF-writing text mode.
"""
from pathlib import Path
import json
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent

# Every committed location the pipeline, collectors, workflows and scripts write (docs/plan.md, Decisions,
# "Line endings and status-only commits (3 Dec 2026)").
GENERATED = ('.football_cache', 'football_output_v2', 'fotmob_collector/data', 'evaluation',
             'research_c6_live_fits.json', 'research_ce3n_live_fits.json',
             'docs/training_refresh_status.json', 'docs/ucl_training_refresh_status.json')
# A file of every type the writers produce: folders' future files must be covered too.
SAMPLE_NAMES = ('new.json', 'new.jsonl', 'new.csv', 'new.md', 'new.txt', 'new.json.gz', 'new.csv.gz')


def git(where, *args, stdin=None):
    return subprocess.run(['git', '-C', str(where), *args], check=True, capture_output=True,
                          input=stdin, stdin=None if stdin is not None else subprocess.DEVNULL)


def attributes(paths, where=ROOT):
    """{path: (text, eol)} from git check-attr, for tracked and not-yet-existing paths alike."""
    out = git(where, 'check-attr', '-z', '--stdin', 'text', 'eol', stdin=b'\0'.join(p.encode() for p in paths)).stdout
    fields = out.split(b'\0')[:-1]
    found = {}
    for i in range(0, len(fields), 3):
        path, name, value = (f.decode() for f in fields[i:i + 3])
        found.setdefault(path, {})[name] = value
    return {path: (v['text'], v['eol']) for path, v in found.items()}


def covered(text, eol):
    """Bytes never converted (-text), or LF in the repository and in every checkout (text eol=lf)."""
    return text == 'unset' or (text == 'set' and eol == 'lf')


class GeneratedPathsCoveredTest(unittest.TestCase):
    def test_every_tracked_generated_file_is_covered(self):
        tracked = [p for p in git(ROOT, 'ls-files', '-z', '--', *GENERATED).stdout.decode().split('\0') if p]
        self.assertGreater(len(tracked), 1000)
        uncovered = sorted(p for p, (text, eol) in attributes(tracked).items() if not covered(text, eol))
        self.assertEqual(uncovered, [], 'generated files git may convert: add a .gitattributes rule')

    def test_this_checkout_holds_the_committed_line_endings(self):
        """On the Windows job (core.autocrlf true) too: no -text file's working copy differs from its commit in line
        endings. A checkout made before 3 Dec 2026 fails here until its one-time rewrite (docs/plan.md, Decisions)."""
        listing = git(ROOT, 'ls-files', '--eol', '-z', '--', *GENERATED).stdout.decode().split('\0')
        stale = []
        for entry in filter(None, listing):
            info, path = entry.split('\t', 1)
            index, worktree, attr = info.split()[:3]
            if attr == 'attr/-text' and index[2:] in ('lf', 'crlf', 'mixed') and worktree[2:] != index[2:]:
                stale.append(f'{path} ({index} {worktree})')
        self.assertEqual(stale[:20], [])

    def test_every_path_the_writers_and_publishers_commit_is_covered(self):
        import github_closing_odds as closing
        import model_activity
        import odds_api_usage
        import publish_api_football_data as api_football
        import publish_bbs_data as bbs
        import publish_fotmob_data as fotmob
        import publish_performance
        import refresh_training_data
        import ucl_training
        out = closing.ROOT
        folders = [api_football.CACHE, api_football.CACHE/'state/observations/match', api_football.CACHE/'state/responses',
                   bbs.CACHE/'state/observations/match', bbs.CACHE/'combined/generations/0123456789abcdef',
                   fotmob.DATA, fotmob.DATA/'checkpoints', fotmob.DATA/'reports', fotmob.DATA/'exports',
                   fotmob.DATA/'normalized/fotmob/EPL/2025_2026', fotmob.FEATURES/'EPL', fotmob.FEATURES/'prematch',
                   closing.DATA, closing.DATA/'observations', out/'raw', out/'raw/prediction_runs/0123',
                   out/'raw/shortlist_history', out/'readable', out/'performance', out/'performance/weekly',
                   out/'performance/clv_report', out/'performance/price_edge_v27', out/'performance/result_sources/T1',
                   publish_performance.SNAPSHOTS/'0123456789abcdef', out/'odds_api_usage', out/'line_history',
                   out/'line_history/2026-12', out/'line_history/drops/2026-12', Path('.football_cache'),
                   Path('.football_cache/europa/sources'), Path('.football_cache/understat'),
                   Path('evaluation'), Path('evaluation/declarations'), Path('evaluation/new_study')]
        files = [api_football.STATUS, api_football.CHECKPOINT, bbs.CHECKPOINT, fotmob.INDEX, fotmob.ALIASES,
                 closing.BUDGET, model_activity.LOG, odds_api_usage.LOG, refresh_training_data.STATUS,
                 ucl_training.STATUS, Path('research_c6_live_fits.json'), Path('research_ce3n_live_fits.json')]
        paths = [f.as_posix() for f in files] + [(d/name).as_posix() for d in folders for name in SAMPLE_NAMES]
        uncovered = sorted(p for p, (text, eol) in attributes(paths).items() if not covered(text, eol))
        self.assertEqual(uncovered, [])

    def test_source_code_and_docs_keep_the_default_handling(self):
        found = attributes(['team_research.py', 'tests/test_gitattributes.py', 'docs/plan.md', 'CLAUDE.md',
                            'register_closing_odds_task.ps1', '.github/workflows/scheduled-forecasts.yml',
                            'research_config.json'])
        self.assertEqual(set(found.values()), {('unspecified', 'unspecified')})


class BytesSurviveCommitAndCheckoutTest(unittest.TestCase):
    """The pipeline's own writers, a commit and a fresh checkout under core.autocrlf true give back the same bytes."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.repo = self.base/'repo'
        git(self.base, 'init', '-q', '-b', 'main', str(self.repo))
        self.configure(self.repo)
        shutil.copyfile(ROOT/'.gitattributes', self.repo/'.gitattributes')

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def configure(repo):
        for key, value in (('user.name', 'test'), ('user.email', 'test@example.test'), ('core.autocrlf', 'true')):
            git(repo, 'config', key, value)

    @staticmethod
    def write_with_pipeline_writers(r):
        """One file per writer and folder; text mode writes CRLF on Windows, the csv module CRLF everywhere."""
        import pandas as pd
        from bbs_data import atomic_json
        from evaluation_diagnostics import write_json as evaluation_json
        import model_activity
        import odds_api_usage
        from performance_tracking import write_csv, write_json
        payload = {'b': [1, 2], 'a': {'nested': 'value'}}
        frame = pd.DataFrame({'fixture': ['A v B', 'C v D'], 'p': [0.25, 0.75]})
        for folder in ('football_output_v2/raw', 'football_output_v2/performance/price_edge_v27',
                       'fotmob_collector/data/checkpoints', 'evaluation/study', '.football_cache'):
            (r/folder).mkdir(parents=True, exist_ok=True)
        write_json(r/'football_output_v2/performance/metrics.json', payload)
        write_csv(r/'football_output_v2/performance/prediction_grades.csv',
                  [{'fixture': 'A v B', 'grade': 'won'}, {'fixture': 'C v D', 'grade': 'lost'}], ['fixture', 'grade'])
        frame.to_csv(r/'football_output_v2/performance/price_edge_v27/picks.csv', index=False)
        frame.to_csv(r/'football_output_v2/raw/master_shortlist.csv', index=False, lineterminator='\n')
        (r/'football_output_v2/raw/league_availability.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
        odds_api_usage.append_log({'run': 1, 'credits': 3}, r)
        model_activity.append(r/model_activity.LOG, [{'id': 'test-1', 'kind': 'test'}])
        atomic_json(r/'.football_cache/api_football/collection_status.json', payload)
        (r/'.football_cache/2627_E0.csv').write_bytes(b'Div,Date\r\nE0,01/08/2026\r\n')  # a download, CRLF
        (r/'fotmob_collector/data/checkpoints/league_EPL_2025_2026.json').write_text(json.dumps(payload, indent=2),
                                                                                    encoding='utf-8')
        evaluation_json(r/'evaluation/study/summary.json', payload)
        (r/'evaluation/study/report.md').write_text('# Study\n\nLine one\nLine two\n', encoding='utf-8')

    def files(self, repo):
        return {p.relative_to(repo).as_posix(): p.read_bytes() for p in repo.rglob('*')
                if p.is_file() and '.git' not in p.relative_to(repo).parts and p.name != '.gitattributes'}

    def committed(self):
        self.write_with_pipeline_writers(self.repo)
        written = self.files(self.repo)
        self.assertEqual(len(written), 12)
        git(self.repo, 'add', '-A')
        git(self.repo, 'commit', '-q', '-m', 'generated data')
        return written

    def test_written_bytes_survive_a_commit_and_a_fresh_checkout(self):
        written = self.committed()
        self.assertEqual(git(self.repo, 'status', '--porcelain').stdout, b'')
        normalised = {p for p, (text, _) in attributes(list(written), self.repo).items() if text != 'unset'}
        self.assertEqual(normalised, {'football_output_v2/raw/master_shortlist.csv',
                                      'football_output_v2/model_activity/activity_log.jsonl'})  # LF writers
        for path, data in written.items():
            self.assertEqual(git(self.repo, 'show', f'HEAD:{path}').stdout, data, path)
        for path in written:
            (self.repo/path).unlink()
        git(self.repo, 'checkout', '--', '.')
        self.assertEqual(self.files(self.repo), written)
        self.assertEqual(git(self.repo, 'status', '--porcelain').stdout, b'')

    def test_a_clone_holds_the_written_bytes_and_rewriting_them_leaves_status_clean(self):
        written = self.committed()
        clone = self.base/'clone'
        git(self.base, '-c', 'core.autocrlf=true', 'clone', '-q', str(self.repo), str(clone))
        self.configure(clone)
        self.assertEqual(self.files(clone), written)
        # The writers run again in the clone with the same content (the two append-only logs start afresh).
        (clone/'football_output_v2/odds_api_usage/usage_log.jsonl').unlink()
        (clone/'football_output_v2/model_activity/activity_log.jsonl').unlink()
        self.write_with_pipeline_writers(clone)
        self.assertEqual(self.files(clone), written)
        self.assertEqual(git(clone, 'status', '--porcelain').stdout, b'')


if __name__ == '__main__':
    unittest.main()
