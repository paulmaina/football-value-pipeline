from offline_test_case import OfflineQuotePolicyTestCase
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import refresh_training_data as refresh

CLOCK = datetime(2026,10,12,tzinfo=timezone.utc)
HEADER = 'Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\n'


def csv_data(rows='E0,11/10/2026,A,B,2,1\n'):
    return (HEADER+rows).encode()


def item(data):
    return {'league':'EPL','division':'E0','year':2026,
            'path':'.football_cache/2627_E0.csv','source_url':'test',
            'content':data,'matches':refresh.inspect_csv(data,'E0',2026,CLOCK)}


class RefreshTests(OfflineQuotePolicyTestCase):
    def test_validation_and_scheduled_rows(self):
        data=csv_data('E0,11/10/2026,A,B,0,0\nE0,18/10/2026,A,C,,\n')
        self.assertEqual(len(refresh.inspect_csv(data,'E0',2026,CLOCK)),1)
        for bad in [b'<html>failure</html>',csv_data(''),
                    csv_data('D1,11/10/2026,A,B,1,0\n'),
                    csv_data('E0,13/10/2026,A,B,1,0\n'),
                    csv_data('E0,11/10/2026,A,B,1,\n'),
                    csv_data('E0,11/10/2026,A,B,-1,0\n'),
                    csv_data('E0,11/10/2026,A,A,1,0\n'),
                    csv_data('E0,11/10/2026,A,B,1,0\n'*2)]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                refresh.inspect_csv(bad,'E0',2026,CLOCK)

    def test_six_seasons_preserve_statistics_and_reject_season_or_result_mismatch(self):
        def fake(url):
            division=url.split('/')[-1][:-4]
            year=2000+int(url.split('/')[-2][:2])
            return f'Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HS,AS,HST,AST\n{division},01/09/{year},A,B,1,0,H,12,8,5,2\n'.encode()
        batch=refresh.fetch_batch(CLOCK,6,fake)
        self.assertEqual(len(batch),6*len(refresh.DIVISIONS))
        self.assertEqual({x['year'] for x in batch},set(range(2021,2027)))
        with tempfile.TemporaryDirectory() as tmp:
            entries=refresh.apply_batch(Path(tmp),batch,CLOCK)
            self.assertTrue(all(x['statistic_nonempty_rows']['HST']==1 for x in entries))
            self.assertEqual((Path(tmp)/batch[0]['path']).read_bytes(),batch[0]['content'])
        for data in [csv_data('E0,01/01/2026,A,B,1,0\n'),
                     b'Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\nE0,11/10/2026,A,B,1,0,A\n']:
            with self.assertRaises(ValueError):refresh.inspect_csv(data,'E0',2026,CLOCK)

    def test_fetch_all_leagues_and_years_without_cache_fallback(self):
        def fake(url):
            division=url.split('/')[-1][:-4]
            year=2000+int(url.split('/')[-2][:2])
            return csv_data(f'{division},01/09/{year},A,B,1,0\n')
        batch=refresh.fetch_batch(CLOCK,4,fake)
        self.assertEqual(len(batch),4*len(refresh.DIVISIONS))
        self.assertEqual(len({x['path'] for x in batch}),4*len(refresh.DIVISIONS))
        self.assertEqual({x['division'] for x in batch},set(refresh.DIVISIONS.values()))
        with self.assertRaises(RuntimeError):
            refresh.fetch_batch(CLOCK,1,lambda url: (_ for _ in ()).throw(RuntimeError('offline')))

    def test_corrections_additions_and_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)
            first=item(csv_data())
            refresh.apply_batch(repo,[first],CLOCK)
            new=item(csv_data('E0,11/10/2026,A,B,3,1\nE0,12/10/2026,C,D,0,0\n'))
            result=refresh.apply_batch(repo,[new],CLOCK)[0]
            self.assertEqual(result['added_matches'],1)
            self.assertEqual(result['corrected_scores'],1)
            self.assertEqual((repo/new['path']).read_bytes(),new['content'])
            self.assertEqual(json.loads((repo/refresh.STATUS).read_text())['files'][0]['latest_completed_date'],'2026-10-12')
            self.assertEqual(refresh.apply_batch(repo,[new],CLOCK)[0]['download_status'],'unchanged')

    def test_a_corrected_date_is_saved_and_counted(self):
        old=csv_data('E0,10/10/2026,C,D,1,0\nE0,11/10/2026,A,B,2,1\n')
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)
            refresh.apply_batch(repo,[item(old)],CLOCK)
            new=item(csv_data('E0,09/10/2026,C,D,1,0\nE0,11/10/2026,A,B,3,1\nE0,12/10/2026,E,F,0,0\n'))
            result=refresh.apply_batch(repo,[new],CLOCK)[0]
            self.assertEqual([result[k] for k in ('completed_matches','corrected_dates','corrected_scores','added_matches')],[3,1,1,1])
            self.assertEqual((repo/new['path']).read_bytes(),new['content'])
            again=refresh.apply_batch(repo,[new],CLOCK)[0]
            self.assertEqual((again['corrected_dates'],again['download_status']),(0,'unchanged'))

    def test_only_the_same_match_counts_as_moved(self):
        day=lambda d,home='A',away='B': (f'2026-10-{d:02d}',home,away)
        moved=refresh.moved
        self.assertEqual(moved({day(1):(1,0)},{day(2):(1,0)}),{day(1):day(2)})
        for new in ({},{day(2):(2,0)},{day(2,'B','A'):(1,0)},{day(2,'A','C'):(1,0)},      # gone, score, ground, club
                    {day(2):(1,0),day(3):(1,0)}):                                          # which of the two?
            self.assertEqual(moved({day(1):(1,0)},new),{},new)
        # A play-off repeats the pairing: the one that is still there is not the one that is gone.
        self.assertEqual(moved({day(1):(1,0),day(20):(1,0)},{day(20):(1,0)}),{})
        self.assertEqual(moved({day(1):(1,0),day(20):(1,0)},{day(2):(1,0),day(20):(1,0)}),{day(1):day(2)})
        self.assertEqual(moved({day(1):(1,0),day(20):(1,0)},{day(2):(1,0)}),{})
        # Two of them moved: the score tells them apart, or nothing does.
        self.assertEqual(moved({day(1):(1,0),day(20):(2,0)},{day(2):(1,0),day(21):(2,0)}),{day(1):day(2),day(20):day(21)})
        self.assertEqual(moved({day(1):(1,0),day(20):(1,0)},{day(2):(1,0),day(21):(1,0)}),{})

    def test_a_file_that_drops_a_finished_match_stays_out_and_the_others_are_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)
            old=item(csv_data('E0,10/10/2026,C,D,1,0\nE0,11/10/2026,A,B,2,1\n'))
            refresh.apply_batch(repo,[old],CLOCK)
            entry=json.loads((repo/refresh.STATUS).read_text())['files'][0]
            valid={**item(csv_data()),'league':'New','path':'.football_cache/new.csv'}
            for bad in (csv_data(),csv_data('E0,10/10/2026,C,X,1,0\nE0,11/10/2026,A,B,2,1\n'),
                        csv_data('E0,09/10/2026,C,D,1,1\nE0,11/10/2026,A,B,2,1\n')):  # gone, another club, another date and score
                (repo/valid['path']).unlink(missing_ok=True)
                refused=[]
                entries=refresh.apply_batch(repo,[item(bad),valid],CLOCK+timedelta(days=1),refused)
                self.assertEqual([x['league'] for x in entries],['New'])
                (failure,)=refused
                self.assertEqual((failure['league'],failure['missing']),('EPL',False))
                self.assertIn('Finished matches of .football_cache/2627_E0.csv are gone or have other clubs: 2026-10-10 C v D 1-0. '
                              "This league's file was not saved. If the site is right, delete that file on main and refresh again",
                              failure['error'].replace('\\','/'))
                with tempfile.TemporaryDirectory() as after:  # what the message says works
                    self.assertEqual(refresh.apply_batch(Path(after),[item(bad)],CLOCK)[0]['league'],'EPL')
                self.assertEqual((repo/old['path']).read_bytes(),old['content'])
                self.assertEqual((repo/valid['path']).read_bytes(),valid['content'])
                files=json.loads((repo/refresh.STATUS).read_text())['files']
                self.assertEqual([x for x in files if x['path']==old['path']],[entry])
            # Without a list for the refusals it says so, once the others are saved.
            (repo/valid['path']).unlink()
            with self.assertRaisesRegex(ValueError,'are gone'):
                refresh.apply_batch(repo,[item(csv_data()),valid],CLOCK)
            self.assertTrue((repo/valid['path']).exists())
            # Nothing good, nothing written.
            before=(repo/refresh.STATUS).read_bytes()
            self.assertEqual(refresh.apply_batch(repo,[item(csv_data())],CLOCK+timedelta(days=2),[]),[])
            self.assertEqual((repo/refresh.STATUS).read_bytes(),before)

    def test_publish_retries_concurrent_commit_and_preserves_remote_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); remote=root/'remote.git'; repo=root/'repo'; other=root/'other'
            def git(path,*args):
                return refresh.git(path,*args)
            subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
            subprocess.run(['git','clone',str(remote),str(repo)],check=True,capture_output=True)
            for k,v in [('user.name','Test'),('user.email','test@example.test')]:git(repo,'config',k,v)
            git(repo,'checkout','-b','main')
            (repo/'README.md').write_text('preserve me')
            git(repo,'add','.');git(repo,'commit','-m','Initial');git(repo,'push','origin','main')
            subprocess.run(['git','clone','--branch','main',str(remote),str(other)],check=True,capture_output=True)
            git(other,'config','user.name','Test');git(other,'config','user.email','test@example.test')
            original=refresh.git; raced=False
            def race(path,*args,**kwargs):
                nonlocal raced
                if args[:3]==('push','origin','HEAD:refs/heads/main') and not raced:
                    raced=True
                    (other/'keep.txt').write_text('concurrent work')
                    original(other,'add','keep.txt');original(other,'commit','-m','Concurrent change')
                    original(other,'push','origin','main')
                return original(path,*args,**kwargs)
            with patch.object(refresh,'git',side_effect=race):
                refresh.publish(repo,[item(csv_data())],CLOCK)
            git(other,'pull','--ff-only')
            self.assertEqual((other/'keep.txt').read_text(),'concurrent work')
            self.assertEqual((other/'README.md').read_text(),'preserve me')
            # A Windows Git checkout can convert this mutable CSV to CRLF.
            # Assert preserved data independently of that representation.
            self.assertEqual((other/'.football_cache/2627_E0.csv').read_bytes().replace(b'\r\n',b'\n'),csv_data())
            self.assertTrue(raced)


AUGUST = datetime(2027,8,14,18,30,tzinfo=timezone.utc)   # England's first match of 2027/28, invented


class SeasonStartTests(OfflineQuotePolicyTestCase):
    """A new season's file is missing at the site until the league has played (Paul, 24 Dec 2026). The nine leagues' files,
    the fixture lists and the git remote are invented."""

    def setUp(self):
        folder=tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.root=Path(folder.name); self.repo=self.root/'repo'; self.remote=self.root/'remote.git'
        run=lambda *a: subprocess.run(['git',*map(str,a)],check=True,capture_output=True)
        run('init','--bare','-b','main',self.remote); run('clone',self.remote,self.repo)
        for k,v in (('user.name','Test'),('user.email','test@example.test'),('core.autocrlf','false')):
            run('-C',self.repo,'config',k,v)
        run('-C',self.repo,'checkout','-B','main')
        (self.repo/'README.md').write_text('invented')
        self.lists=self.repo/refresh.FOTMOB_LISTS; self.lists.mkdir(parents=True)
        self.stored('EPL',AUGUST)
        self.commit()
        self.answers={}     # division -> an exception or a file's bytes, instead of a good file

    def commit(self):
        for args in (('add','.'),('commit','-m','Invented'),('push','origin','main')):
            subprocess.run(['git','-C',str(self.repo),*args],check=True,capture_output=True)

    def stored(self,league,*kickoffs,season='2027-2028',**extra):
        (self.lists/f'league_{league}_{season}.json').write_text(json.dumps({'fixture_list':[
            {'kickoff_utc':k.strftime('%Y-%m-%dT%H:%M:%SZ'),'postponed':False,'cancelled':False,**extra} for k in kickoffs]}))

    def download(self,url):
        division=url.split('/')[-1][:-4]
        answer=self.answers.get(division,csv_data(f'{division},01/08/2027,A,B,1,0\n'))
        if isinstance(answer,Exception): raise answer
        return answer

    def run_job(self,clock,*args):
        """(whether the run is red, the run page, the log)."""
        page,log=self.root/'page.md',io.StringIO(); page.unlink(missing_ok=True)
        environment={'GITHUB_STEP_SUMMARY':str(page),'GITHUB_ACTIONS':'true'}
        def fetch(*a,**k): return self.fetch(*a,**{**k,'downloader':self.download})
        self.fetch=refresh.fetch_batch
        with patch.object(refresh,'datetime',type('Clock',(datetime,),{'now':classmethod(lambda cls,tz=None:clock)})), \
                patch.object(refresh,'fetch_batch',fetch), patch.dict(os.environ,environment), contextlib.redirect_stdout(log):
            try: refresh.main(['--repo',str(self.repo),'--method','football-data.co.uk','--publish',*args]); red=False
            except RuntimeError as exc: red=str(exc)
        return red,page.read_text(encoding='utf-8'),log.getvalue()

    def saved(self):
        out=subprocess.run(['git','-C',str(self.remote),'ls-tree','-r','--name-only','main'],check=True,capture_output=True,text=True)
        return {line.split('_')[-1][:-4] for line in out.stdout.split() if '/2728_' in line}

    def test_before_the_first_match_the_file_may_be_missing_and_the_run_stays_green(self):
        everyone=set(refresh.DIVISIONS.values())
        for answer in (refresh.NotPublished('No such file yet (HTTP 404): x'),csv_data(''),csv_data('E0,14/08/2027,A,B,,\n')):
            self.answers={'E0':answer}
            red,page,log=self.run_job(AUGUST-timedelta(hours=1))
            self.assertIs(red,False)
            self.assertIn("- EPL 2027: its first match is on 14 Aug 2027 (FotMob's stored fixture list). "
                          'A file still missing on 17 Aug 2027 at 18:30 UTC is reported',page)
            self.assertNotIn('Not saved',page); self.assertNotIn('::error',log)
            self.assertEqual(self.saved(),everyone-{'E0'})

    def test_three_days_after_the_first_match_a_missing_file_is_reported_and_the_others_are_saved(self):
        self.answers={'E0':refresh.NotPublished('No such file yet (HTTP 404): x')}
        for wait in (timedelta(hours=3),timedelta(days=2),timedelta(days=3)-timedelta(minutes=1)):
            red,page,log=self.run_job(AUGUST+wait)
            self.assertIs(red,False)
            self.assertIn('- EPL 2027: its first match was on 14 Aug 2027',page); self.assertNotIn('::error',log)
        red,page,log=self.run_job(AUGUST+timedelta(days=3))
        self.assertEqual(red,'results file not saved for EPL 2027')
        self.assertIn('- EPL 2027: No such file yet (HTTP 404): x, and its first match was on 14 Aug 2027',page)
        self.assertIn('::error title=League results file not saved::EPL 2027: No such file yet',log)
        self.assertEqual(self.saved(),set(refresh.DIVISIONS.values())-{'E0'})
        self.assertIn('| LaLiga | 2027 | 1 |',page)
        self.answers={}
        self.assertIs(self.run_job(AUGUST+timedelta(days=4))[0],False)
        self.assertEqual(self.saved(),set(refresh.DIVISIONS.values()))

    def test_before_the_season_every_file_is_missing_and_nothing_is_written(self):
        for league in refresh.DIVISIONS: self.stored(league,AUGUST)
        self.answers={d:refresh.NotPublished('No such file yet (HTTP 404): x') for d in refresh.DIVISIONS.values()}
        head=refresh.git(self.repo,'rev-parse','origin/main').stdout
        red,page,_=self.run_job(datetime(2027,7,2,tzinfo=timezone.utc))
        self.assertEqual((red,page.count('its first match is on')),(False,9))
        refresh.git(self.repo,'fetch','origin','main')
        self.assertEqual(refresh.git(self.repo,'rev-parse','origin/main').stdout,head)

    def test_any_other_fault_is_reported_before_the_first_match_too(self):
        self.answers={'E0':RuntimeError('Download failed: timed out'),'SP1':b'<html>failure</html>'}
        red,page,_=self.run_job(AUGUST-timedelta(days=3))
        self.assertEqual(red,'results file not saved for EPL 2027, LaLiga 2027')
        self.assertIn('- EPL 2027: RuntimeError: Download failed: timed out',page)
        self.assertIn('- LaLiga 2027: ValueError: Missing required CSV columns',page)
        self.assertEqual(len(self.saved()),7)

    def test_a_match_that_is_gone_holds_back_its_own_league_only(self):
        self.run_job(AUGUST)
        self.answers={'E0':csv_data('E0,01/08/2027,A,C,1,0\n'),'SP1':csv_data('SP1,01/08/2027,A,B,1,0\nSP1,14/08/2027,C,D,2,2\n'),
                      'D1':csv_data('D1,02/08/2027,A,B,1,0\n')}
        red,page,log=self.run_job(AUGUST+timedelta(days=1))
        self.assertEqual(red,'results file not saved for EPL 2027')
        self.assertIn('are gone or have other clubs: 2027-08-01 A v B 1-0',page)
        self.assertIn('If the site is right, delete that file on main and refresh again',page)
        self.assertIn('Bundesliga 2027: updated; 1 matches; latest 2027-08-02; added 0; corrected dates 1',log)
        show=lambda d: subprocess.run(['git','-C',str(self.remote),'show',f'main:.football_cache/2728_{d}.csv'],check=True,
                                      capture_output=True).stdout
        self.assertIn(b'A,B',show('E0')); self.assertIn(b'14/08/2027',show('SP1')); self.assertIn(b'02/08/2027',show('D1'))

    def test_a_missing_file_of_a_past_season_is_reported(self):
        self.answers={}
        good=self.download
        self.download=lambda url: (_ for _ in ()).throw(refresh.NotPublished('gone')) if '/2627/E0' in url else (
            good(url) if '/2728/' in url else good(url).replace(b'2027',b'2026'))
        red,page,_=self.run_job(AUGUST-timedelta(days=1),'--seasons-back','2')
        self.assertEqual(red,'results file not saved for EPL 2026')
        self.assertIn('- EPL 2026: gone',page)

    def test_when_the_first_match_is(self):
        first=lambda: refresh.first_match(self.repo,'EPL',2027)[0]
        self.stored('EPL',AUGUST+timedelta(days=7),AUGUST)
        self.assertEqual(first(),AUGUST)
        # A postponed opener is not the first match, and without a list last season's first match counts, a year on.
        for write in (lambda: self.stored('EPL',AUGUST,postponed=True),lambda: self.stored('EPL'),
                      lambda: (self.lists/'league_EPL_2027-2028.json').write_text('broken'),
                      lambda: (self.lists/'league_EPL_2027-2028.json').unlink()):
            write()
            self.stored('EPL',datetime(2026,8,29,14,tzinfo=timezone.utc),datetime(2026,8,21,19,tzinfo=timezone.utc),season='2026-2027')
            self.assertEqual(refresh.first_match(self.repo,'EPL',2027),
                             (datetime(2027,8,20,19,tzinfo=timezone.utc),"last season's first match, a year on"))
            (self.lists/'league_EPL_2026-2027.json').unlink()
            self.assertIsNone(first())
        missing={'league':'EPL','division':'E0','year':2027,'missing':True,'error':'No such file yet'}
        self.assertEqual(refresh.explained(self.repo,missing,AUGUST-timedelta(days=30)),(False,'EPL 2027: No such file yet'))

    def test_the_stored_lists_give_this_season_s_first_match_days(self):
        """For all nine leagues FotMob's list and football-data.co.uk's file agree on it, to the day."""
        root=Path(refresh.__file__).parent
        for league,division in refresh.DIVISIONS.items():
            start,source=refresh.first_match(root,league,2026)
            content=(root/refresh.CACHE/f'2627_{division}.csv').read_bytes()
            days=[day for day,_,_ in refresh.inspect_csv(content,division,2026,datetime.now(timezone.utc))]
            self.assertEqual((start.date().isoformat(),source),(min(days),"FotMob's stored fixture list"),league)

    def test_only_a_missing_file_counts_as_missing(self):
        answer=lambda code: patch('urllib.request.urlopen',side_effect=urllib.error.HTTPError('u',code,'x',None,None))
        with patch('time.sleep') as slept:
            for code in (404,300,410):
                with answer(code) as asked,self.assertRaises(refresh.NotPublished): refresh.download('http://invented.test')
                self.assertEqual(asked.call_count,1)
            with answer(503) as asked,self.assertRaisesRegex(RuntimeError,'Download failed'): refresh.download('http://invented.test')
            self.assertEqual((asked.call_count,slept.call_count),(3,2))


if __name__=='__main__':
    unittest.main()
