"""Patient Management Software: private patient records for one doctor, on one computer."""
import hmac, io, json, os, secrets, sys, threading, time, zipfile
from datetime import date, timedelta
from flask import Flask, abort, g, redirect, render_template, request, send_file, url_for
from vault import Vault, Locked, Stale, now
from forms import FORMS, KINDS, TITLES, SCALES, OFTEN, band

PRACTICE = True     # Made-up patients only. Change this only after the checks listed in README.md.
IDLE = 10 * 60      # Seconds without use before the screen locks
HERE = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
today = lambda: now().date().isoformat()

def create(folder, backups):
    os.makedirs(folder, exist_ok=True)
    app = Flask(__name__, root_path=HERE); app.config['MAX_CONTENT_LENGTH'] = 2_000_000
    V = Vault(os.path.join(folder, 'practice.db' if PRACTICE else 'records.db')); app.vault = V
    S = {}; guard = threading.Lock(); app.sessions = S; app.backup_note = None

    def end(sid=None):
        with guard:
            S.pop(sid, None) if sid else S.clear()
            if not S: V.cache.clear()
    def backup():
        try: V.backup(backups); app.backup_note = None; return True
        except Exception as e: app.backup_note = f'The last backup failed: {e}'; return False
    app.do_backup = backup
    def begin(key):
        sid = secrets.token_urlsafe(32)
        with guard: S[sid] = dict(key=key, seen=time.monotonic(), csrf=secrets.token_urlsafe(24))
        return sid
    def signed(resp, sid): resp.set_cookie('sid', sid, httponly=True, samesite='Strict'); return resp

    OPEN = {'static', 'login', 'setup', 'recover'}
    @app.before_request
    def check():
        # Only this computer may talk to the app, and only pages of the app itself may post to it.
        if request.host.rsplit(':', 1)[0] not in ('127.0.0.1', 'localhost'): abort(403)
        if request.method == 'POST' and request.headers.get('Origin') not in (None, request.host_url.rstrip('/')): abort(403)
        for k in [k for k, s in list(S.items()) if time.monotonic() - s['seen'] > IDLE]: end(k); V.log('Locked after no use')
        g.sid = request.cookies.get('sid', ''); g.s = S.get(g.sid)
        if g.s:
            g.key = g.s['key']
            if request.endpoint != 'static': g.s['seen'] = time.monotonic()
            if request.method == 'POST' and request.endpoint not in OPEN and not hmac.compare_digest(g.s['csrf'], request.form.get('csrf', '')): abort(403)
        elif request.endpoint not in OPEN:
            if request.method == 'POST': return 'locked', 401
            return redirect(url_for('login', next=request.full_path.rstrip('?')) if V.ready() else url_for('setup'))
    @app.after_request
    def headers(r):
        r.headers.update({'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; form-action 'self'; base-uri 'none'", 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'same-origin'})
        if request.endpoint != 'static': r.headers['Cache-Control'] = 'no-store'
        return r
    def nice(d):
        try: x = date.fromisoformat((d or '')[:10]); return f'{x.day} {x:%b %Y}'
        except ValueError: return d or ''
    def age(d):
        try: b = date.fromisoformat(d); t = now().date(); return t.year - b.year - ((t.month, t.day) < (b.month, b.day))
        except (ValueError, TypeError): return None
    app.jinja_env.filters.update(nice=nice, age=age)
    @app.context_processor
    def common(): return dict(practice=PRACTICE, s=g.get('s'), today=today(), TITLES=TITLES, FORMS=FORMS, SCALES=SCALES, band=band, idle=IDLE, backup_note=app.backup_note)

    # ---- getting in
    def bad_pw(p, q): return 'Use at least 12 characters. Four or five unrelated words work well.' if len(p) < 12 else 'The two passwords are different.' if p != q else None
    def wait(e): n = int(e.args[0]); return f'Too many wrong tries. Try again in {n // 60 + 1} minutes.' if n > 60 else f'Too many wrong tries. Try again in {n} seconds.'
    @app.route('/setup', methods=['GET', 'POST'])
    def setup():
        if V.ready(): return redirect('/')
        err = None
        if request.method == 'POST':
            err = bad_pw(request.form['pw'], request.form['pw2'])
            if not err:
                key, code = V.setup(request.form['pw']); V.log('Set up')
                if PRACTICE and request.form.get('sample'):
                    from sample import fill; fill(V, key)
                return signed(app.make_response(render_template('code.html', code=code)), begin(key))
        return render_template('door.html', page='setup', err=err)
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if not V.ready(): return redirect('/setup')
        err = None; nxt = request.values.get('next', '/')
        if not nxt.startswith('/') or nxt.startswith('//') or '\\' in nxt: nxt = '/'
        if request.method == 'POST':
            try:
                key = V.unlock(request.form['pw'])
                if key: return signed(redirect(nxt), begin(key))
                err = 'That password isn’t right.'
            except Locked as e: err = wait(e)
        return render_template('door.html', page='login', err=err, next=nxt)
    @app.route('/recover', methods=['GET', 'POST'])
    def recover():
        if not V.ready(): return redirect('/setup')
        err = None
        if request.method == 'POST':
            err = bad_pw(request.form['pw'], request.form['pw2'])
            if not err:
                try:
                    key = V.unlock(request.form['code'], 'recovery')
                    if key: end(); V.change_password(key, request.form['pw']); return signed(app.make_response(render_template('code.html', code=V.renew_recovery(key))), begin(key))
                    err = 'That recovery code isn’t right.'
                except Locked as e: err = wait(e)
        return render_template('door.html', page='recover', err=err)
    @app.post('/lock')
    def lock(): V.log('Locked'); end(); backup(); return redirect('/login')
    @app.post('/alive')
    def alive(): return '', 204

    # ---- patients
    live = lambda rows: [r for r in rows if not r.get('void')]
    def patient(pid):
        p = V.one(g.key, pid)
        if not p or p['kind'] != 'patient': abort(404)
        return p
    def group(rows):
        out = {}
        for r in live(rows): out.setdefault(r['pid'], []).append(r)
        return out
    def risk(visits, scores):
        """High if the latest assessment says so. A PHQ-9 self-harm answer since then asks for a review."""
        order = sorted((v for v in visits if not v.get('void')), key=lambda v: (v['date'], v['id']))
        # Each kind of risk keeps its own latest answer, so "Not assessed" never clears an earlier alert.
        last = {k: next((v for v in reversed(order) if v[k] != 'Not assessed'), None) for k in ('selfrisk', 'otherrisk')}
        at = lambda level: [v['date'] for k, v in last.items() if v and v[k] == level]
        if at('High'): return dict(level='high', text='High risk at last assessment', date=max(at('High')))
        own = last['selfrisk']
        q = [s for s in scores if not s.get('void') and s['tool'] == 'PHQ-9' and s['items'][8] > 0 and (not own or (s['date'], s['id']) > (own['date'], own['id']))]
        if q: return dict(level='review', text='Self-harm answer on PHQ-9 needs a risk review', date=max(s['date'] for s in q))
        if at('Medium'): return dict(level='medium', text='Medium risk at last assessment', date=max(at('Medium')))
    def risks():
        a, b = group(V.all(g.key, 'visit')), group(V.all(g.key, 'score'))
        return {i: r for i in set(a) | set(b) if (r := risk(a.get(i, []), b.get(i, [])))}

    @app.get('/')
    def home():
        t = today(); names = {p['id']: p for p in V.all(g.key, 'patient')}; rk = risks()
        ap = sorted(live(V.all(g.key, 'appt')), key=lambda a: (a['date'], a['time']))
        missed = [a for a in ap if a['status'] == 'Missed' and not a.get('action')]
        unmarked = [a for a in ap if a['status'] == 'Booked' and a['date'] < t]
        hot = lambda a: rk.get(a['pid'], {}).get('level') in ('high', 'review')
        tests = sorted((x for x in live(V.all(g.key, 'test')) if not x.get('done') and x['due'] <= (now().date() + timedelta(14)).isoformat()), key=lambda x: x['due'])
        return render_template('home.html', names=names, risks=rk, urgent=[a for a in missed + unmarked if hot(a)], missed=[a for a in missed if not hot(a)], unmarked=[a for a in unmarked if not hot(a)],
            day=[a for a in ap if a['date'] == t and a['status'] != 'Cancelled'], coming=[a for a in ap if a['date'] > t and a['status'] == 'Booked'][:8], tests=tests, drafts=[draft_link(k, names) for k in V.drafts()])
    def draft_link(k, names):
        pid, kind, eid = k.split('/'); pid, eid = int(pid), int(eid)
        return dict(text=f"{TITLES[kind]}: {names[pid]['name'] if pid in names else 'new patient' if kind == 'patient' else 'clinic'}", url=url_for('edit', id=eid) if eid else url_for('new_patient') if kind == 'patient' else url_for('add', pid=pid, kind=kind))
    @app.get('/patients')
    def patients():
        return render_template('patients.html', rows=sorted(V.all(g.key, 'patient'), key=lambda p: p['name'].lower()), risks=risks())
    def bundle(pid):
        rows = V.all(g.key, pid=pid); by = {k: [] for k in KINDS}
        for r in rows:
            if r['kind'] in by: by[r['kind']].append(r)
        for k in by: by[k].sort(key=lambda r: (r.get('date') or r.get('due') or r.get('start') or '', r.get('time', ''), r['id']), reverse=True)
        return by
    @app.get('/patient/<int:pid>')
    def view(pid):
        p, by = patient(pid), bundle(pid); tab = request.args.get('tab', 'summary')
        if tab not in ['summary', 'details'] + KINDS: abort(404)
        V.log('Opened: ' + tab, pid); notes = []
        a = age(p.get('dob'))
        if a is not None and a < 18 and not p.get('guardian'): notes.append('Under 18, and no guardian is recorded.')
        latest = {}
        for c in reversed(live(by['consent'])): latest[c['what']] = c['answer']
        if latest.get('Treatment') != 'Given': notes.append('No current consent for treatment is recorded.')
        return render_template('patient.html', p=p, by=by, live=live, tab=tab, risk=risk(by['visit'], by['score']), notes=notes, meds=[m for m in live(by['med']) if not m.get('stop') or m['stop'] > today()], tests=[x for x in live(by['test']) if not x.get('done')], latest=latest)

    # ---- one screen for adding and changing every kind of entry
    def take(kind, f):
        data, miss = {}, []
        for x in FORMS[kind][1]:
            if x[0] == '#': continue
            v = f.get(x[0], '').strip()[:20000]
            if x[2] == 'select' and v and v not in x[3]: v = ''
            if x[2] == 'date' and v:
                try: v = date.fromisoformat(v).isoformat()
                except ValueError: v = ''
            if x[2] == 'number' and v:
                try: v = f'{float(v):.2f}' if 0 <= float(v) < 1e9 else ''
                except ValueError: v = ''
            if x[1].endswith('*') and not v: miss.append(x[1][:-1])
            data[x[0]] = v
        return data, miss
    def form(kind, pid, old=None):
        p = patient(pid) if pid else None; id = old['id'] if old else 0; dk = f'{pid}/{kind}/{id}'; err = None
        vals = dict(old or {k: today() for k in ('date', 'start')})
        if kind == 'appt' and not old: vals['status'] = 'Booked'
        if request.method == 'POST':
            data, miss = take(kind, request.form); vals = {**vals, **data}
            if miss: err = 'Please fill in: ' + ', '.join(miss) + '.'
            else:
                try: new = V.save(g.key, pid, kind, data, id or None, int(request.form.get('v') or 0))
                except Stale: err = 'This entry was changed somewhere else since you opened it. Copy anything you need, then open it again.'
                else:
                    V.drop_draft(dk)
                    return redirect('/settings' if kind == 'clinic' else url_for('view', pid=new, tab='details') if kind == 'patient' else url_for('view', pid=pid, tab=kind))
        d = V.get_draft(g.key, dk) if not err else None
        if d: vals.update({k: v for k, v in d.items() if k in {x[0] for x in FORMS[kind][1]}})
        return render_template('form.html', kind=kind, title=FORMS[kind][0], fields=FORMS[kind][1], vals=vals, p=p, old=old, dk=dk, err=err, restored=bool(d))
    @app.route('/new', methods=['GET', 'POST'])
    def new_patient(): return form('patient', 0)
    @app.route('/patient/<int:pid>/add/<kind>', methods=['GET', 'POST'])
    def add(pid, kind):
        if kind not in KINDS: abort(404)
        if kind != 'score': return form(kind, patient(pid)['id'])
        p = patient(pid); tool = request.values.get('tool', 'PHQ-9'); err = None
        if tool not in SCALES: abort(404)
        if request.method == 'POST':
            items = [request.form.get(f'q{i}', '') for i in range(len(SCALES[tool][0]))]
            try: when = date.fromisoformat(request.form.get('date', '')).isoformat()
            except ValueError: when = None
            if when and all(i in ('0', '1', '2', '3') for i in items):
                items = [int(i) for i in items]; V.save(g.key, pid, 'score', dict(date=when, tool=tool, items=items, total=sum(items)))
                return redirect(url_for('view', pid=pid, tab='score'))
            err = 'Please give the date and answer every question.'
        return render_template('score.html', p=p, tool=tool, often=OFTEN, err=err)
    @app.route('/entry/<int:id>', methods=['GET', 'POST'])
    def edit(id):
        old = V.one(g.key, id)
        if not old or old['kind'] not in FORMS or old.get('void'): abort(404)
        return form(old['kind'], old['pid'], old)
    @app.route('/clinic', methods=['GET', 'POST'])
    def clinic_form(): c = clinic(); return form('clinic', 0, c if c.get('id') else None)
    @app.post('/entry/<int:id>/void')
    def void(id):
        old = V.one(g.key, id); why = request.form.get('why', '').strip()[:500]
        if not old or old['kind'] not in KINDS or old.get('void') or not why: abort(400)
        V.save(g.key, old['pid'], old['kind'], {k: v for k, v in old.items() if k not in ('id', 'v', 'pid', 'kind', 'at')} | dict(void=why), id, old['v'])
        return redirect(url_for('view', pid=old['pid'], tab=old['kind']))
    @app.get('/entry/<int:id>/history')
    def history(id):
        h = V.history(g.key, id)
        if not h or h[0]['kind'] == 'clinic': abort(404)
        V.log('Opened: history', h[0]['pid'])
        return render_template('history.html', h=h, p=patient(h[0]['pid']))
    @app.post('/draft')
    def draft():
        k = request.form.get('dk', '').split('/')
        if len(k) != 3 or k[1] not in FORMS or not k[0].isdigit() or not k[2].isdigit(): abort(400)
        if request.form.get('discard'): V.drop_draft('/'.join(k)); return redirect(url_for('edit', id=int(k[2])) if int(k[2]) else url_for('new_patient') if k[1] == 'patient' else url_for('add', pid=int(k[0]), kind=k[1]) if int(k[0]) else '/clinic')
        V.put_draft(g.key, '/'.join(k), {x[0]: request.form.get(x[0], '')[:20000] for x in FORMS[k[1]][1] if x[0] != '#'}); return '', 204

    # ---- printing and copies
    def clinic(): c = V.all(g.key, 'clinic'); return c[0] if c else dict(doctor='Dr Anugraha', clinic='Nirai Mind Clinic')
    @app.get('/print/<what>/<int:id>')
    def printed(what, id):
        if what in ('bill', 'letter'):
            e = V.one(g.key, id)
            if not e or e['kind'] != what or e.get('void'): abort(404)
            p = patient(e['pid'])
        elif what in ('prescription', 'record'): p, e = patient(id), None
        else: abort(404)
        V.log('Print view: ' + what, p['id']); by = bundle(p['id'])
        return render_template('print.html', what=what, p=p, e=e, c=clinic(), by={k: live(x) for k, x in by.items()}, meds=[m for m in live(by['med']) if not m.get('stop') or m['stop'] > today()])
    @app.route('/settings', methods=['GET', 'POST'])
    def settings():
        err = ok = None
        if request.method == 'POST':
            do = request.form.get('do')
            if do == 'backup': ok = f'Backup saved in {backups}' if backup() else None
            else:
                try: right = V.unlock(request.form.get('pw', ''))
                except Locked as e: right = None; err = wait(e)
                if not right: err = err or 'That password isn’t right. Nothing was changed.'
                elif do == 'password':
                    err = bad_pw(request.form['new'], request.form['new2'])
                    if not err: V.change_password(g.key, request.form['new']); ok = 'Password changed.'
                elif do == 'code': return render_template('code.html', code=V.renew_recovery(g.key))
                elif do == 'export':
                    V.log('Exported all records'); out = io.BytesIO(); rows = [h for i in sorted(e['id'] for e in V.all(g.key)) for h in V.history(g.key, i)]
                    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z: z.writestr('all-records.json', json.dumps(rows, indent=1, ensure_ascii=False))
                    out.seek(0); return send_file(out, download_name=f'patient-records-{today()}.zip', as_attachment=True)
        return render_template('settings.html', err=err, ok=ok, backups=backups, c=clinic())
    @app.get('/log')
    def log(): return render_template('log.html', rows=V.read_log(), names={p['id']: p['name'] for p in V.all(g.key, 'patient')})
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(400)
    def oops(e): return render_template('oops.html'), e.code
    return app
