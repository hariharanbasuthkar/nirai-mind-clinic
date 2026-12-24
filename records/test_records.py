import os, pathlib, re, sqlite3, tempfile, unittest
import vault, app as A
from datetime import timedelta
PW = 'four quiet river stones'
day = lambda n=0: (vault.now().date() + timedelta(n)).isoformat()

class Records(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.kdf = vault._derive; vault._derive = lambda s, salt: vault.hashlib.scrypt(s.encode(), salt=salt, n=2, r=8, p=1, dklen=32)
    @classmethod
    def tearDownClass(c): vault._derive = c.kdf
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.bk = os.path.join(self.t.name, 'b'); self.app = A.create(self.t.name, self.bk); self.V = self.app.vault
        self.c = self.app.test_client(); r = self.c.post('/setup', data=dict(pw=PW, pw2=PW)); self.code = re.search(r'class="code">([^<]+)', r.text)[1]
    def tearDown(self): self.t.cleanup()
    @property
    def key(self): return next(iter(self.app.sessions.values()))['key']
    def post(self, u, **d): d.setdefault('csrf', next(iter(self.app.sessions.values()))['csrf']); return self.c.post(u, data=d)
    def person(self, **k): r = self.post('/new', **{'name': 'Zebra Testname', **k}); return int(re.search(r'/patient/(\d+)', r.location)[1])
    def visit(self, p, **k): return self.post(f'/patient/{p}/add/visit', **{'date': day(), 'selfrisk': 'Low', 'otherrisk': 'None identified', **k})

    def test_nothing_readable_on_disk_or_in_backup(self):
        p = self.person(phone='98765'); self.visit(p, reason='Quokka secret'); self.post('/draft', dk=f'{p}/visit/0', reason='Quokka draft'); self.post('/settings', do='backup')
        files = [self.V.path] + [os.path.join(self.bk, f) for f in os.listdir(self.bk)]; self.assertEqual(len(files), 2)
        for f in files:
            raw = pathlib.Path(f).read_bytes()
            for s in (b'Zebra', b'98765', b'Quokka', PW.encode()): self.assertNotIn(s, raw)
        self.assertEqual(vault.Vault(files[1]).all(self.key, 'patient')[0]['name'], 'Zebra Testname')
    def test_locked_pages_and_csrf(self):
        p = self.person(); x = self.app.test_client()
        for u in ('/', '/patients', f'/patient/{p}', f'/print/record/{p}', '/log', '/settings', f'/entry/{p}'): self.assertIn('/login', x.get(u).location)
        self.assertEqual(self.post('/new', name='x', csrf='bad').status_code, 403)
        self.assertEqual(self.c.get('/', headers={'Host': 'evil.example'}).status_code, 403)
        self.post('/lock'); self.assertIn('/login', self.c.get('/').location); self.assertFalse(self.V.cache)
    def test_wrong_passwords_wait(self):
        for _ in range(5): self.assertIn('isn’t right', self.c.post('/login', data=dict(pw='nope')).text)
        self.assertIn('Too many', self.c.post('/login', data=dict(pw=PW)).text)
    def test_login_ignores_outside_address(self):
        for n in ('//evil.example', 'https://evil.example', '/\\evil.example'): self.assertEqual(self.c.post('/login', data=dict(pw=PW, next=n)).location, '/')
    def test_recovery(self):
        p = self.person(); new = 'another long password'
        r = self.c.post('/recover', data=dict(code=self.code.lower(), pw=new, pw2=new)); self.assertIn('recovery code', r.text)
        self.assertIn('Zebra', self.c.get(f'/patient/{p}').text); self.assertIsNone(self.V.unlock(PW)); self.assertIsNone(self.V.unlock(self.code, 'recovery')); self.assertTrue(self.V.unlock(new))
    def test_idle_lock(self):
        for s in self.app.sessions.values(): s['seen'] -= A.IDLE + 1
        self.assertIn('/login', self.c.get('/').location)
    def test_versions_are_kept(self):
        p = self.person(); self.visit(p, reason='First words'); e = self.V.all(self.key, 'visit')[0]
        d = dict(date=day(), selfrisk='Low', otherrisk='Low', reason='Second words', v=1); self.post(f"/entry/{e['id']}", **d)
        t = self.c.get(f"/entry/{e['id']}/history").text; self.assertIn('First words', t); self.assertIn('Second words', t)
        self.assertIn('changed somewhere else', self.post(f"/entry/{e['id']}", **d).text)
        self.post(f"/entry/{e['id']}/void", why='Wrong patient'); self.assertIn('Entered in error', self.c.get(f'/patient/{p}?tab=visit').text)
        for q in ('delete from entry', 'update entry set v=9', 'delete from log'):
            with self.assertRaises(sqlite3.DatabaseError), self.V.db() as d: d.execute(q)
    def test_moved_entry_is_rejected(self):
        a, b = self.person(), self.person(); self.visit(a); e = self.V.all(self.key, 'visit')[0]; self.V.cache.clear()
        with self.V.db() as d: d.execute('drop trigger entry_no_update'); d.execute('update entry set pid=? where id=?', (b, e['id']))
        with self.assertRaises(vault.InvalidTag): self.V.all(self.key, 'visit')
    def test_high_risk_missed_visit(self):
        p = self.person(phone='555'); self.visit(p, selfrisk='High'); self.post(f'/patient/{p}/add/appt', date=day(-1), time='10:00', status='Booked')
        self.assertIn('Call today', self.c.get('/').text); a = self.V.all(self.key, 'appt')[0]
        self.post(f"/entry/{a['id']}", date=day(-1), time='10:00', status='Missed', v=1); self.assertIn('Call today', self.c.get('/').text)
        self.post(f"/entry/{a['id']}", date=day(-1), time='10:00', status='Missed', action='Called, safe', v=2); self.assertNotIn('Call today', self.c.get('/').text)
    def test_unassessed_visit_keeps_high_risk(self):
        p = self.person(); self.visit(p, date=day(-7), selfrisk='High'); self.visit(p, selfrisk='Not assessed', otherrisk='Not assessed'); self.assertIn('High risk', self.c.get(f'/patient/{p}').text)
    def test_partial_assessment_keeps_high_risk(self):
        p = self.person(); self.visit(p, date=day(-7), selfrisk='High'); self.visit(p, selfrisk='Not assessed', otherrisk='Low'); self.assertIn('High risk', self.c.get(f'/patient/{p}').text)
    def test_phq9(self):
        p = self.person(); self.visit(p, date=day(-7)); q = {f'q{i}': 1 for i in range(9)}
        self.post(f'/patient/{p}/add/score', tool='PHQ-9', date=day(), **q); t = self.c.get(f'/patient/{p}').text; self.assertIn('needs a risk review', t); self.assertIn('mild', t)
        del q['q8']; self.assertIn('answer every question', self.post(f'/patient/{p}/add/score', tool='PHQ-9', date=day(), **q).text)
        self.assertEqual([A.band('PHQ-9', n) for n in (4, 5, 9, 10, 15, 20)], ['Minimal', 'Mild', 'Mild', 'Moderate', 'Moderately severe', 'Severe'])
    def test_draft_returns_after_lock(self):
        p = self.person(); self.post('/draft', dk=f'{p}/visit/0', reason='Half a note'); self.post('/lock'); self.c.post('/login', data=dict(pw=PW))
        self.assertIn('Half a note', self.c.get(f'/patient/{p}/add/visit').text); self.assertIn('Unfinished', self.c.get('/').text); self.visit(p); self.assertEqual(self.V.drafts(), [])
    def test_patient_copy_and_prints(self):
        p = self.person(name='<script>x</script>'); self.visit(p, private='Hidden thought', plan='Shared plan'); self.post(f'/patient/{p}/add/bill', date=day(), item='Consultation', amount='500', paid='UPI'); self.post(f'/patient/{p}/add/letter', date=day(), title='Note', body='Hello')
        self.post(f'/patient/{p}/add/med', drug='Sample', dose='1 mg', how='Daily', start=day())
        t = self.c.get(f'/print/record/{p}').text; self.assertIn('Shared plan', t); self.assertNotIn('Hidden thought', t); self.assertNotIn('<script>x', t)
        ids = {e['kind']: e['id'] for e in self.V.all(self.key)}
        for u in (f'bill/{ids["bill"]}', f'letter/{ids["letter"]}', f'prescription/{p}'): self.assertEqual(self.c.get('/print/' + u).status_code, 200)
    def test_every_screen_with_sample_patients(self):
        from sample import fill; fill(self.V, self.key)
        for p in self.V.all(self.key, 'patient'):
            for k in ['summary', 'details'] + A.KINDS: self.assertEqual(self.c.get(f"/patient/{p['id']}?tab={k}").status_code, 200)
            for k in A.KINDS: self.assertEqual(self.c.get(f"/patient/{p['id']}/add/{k}").status_code, 200)
        for u in ('/', '/patients', '/settings', '/log', '/clinic', '/new'): self.assertEqual(self.c.get(u).status_code, 200)
    def test_export_needs_password(self):
        self.person(); self.assertIn('isn’t right', self.post('/settings', do='export', pw='no').text); r = self.post('/settings', do='export', pw=PW); self.assertEqual(r.data[:2], b'PK')

if __name__ == '__main__': unittest.main()
