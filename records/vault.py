"""Encrypted storage. Everything typed about a patient is encrypted before it reaches the disk.

A random data key encrypts the records. That key is itself stored twice, locked once by the
password and once by the recovery code. Without one of those two, the records cannot be read by anyone.
Entries are never overwritten: each change adds a version, and the database refuses edits and deletes.
"""
import base64, hashlib, json, os, sqlite3, threading, unicodedata
from datetime import datetime, timedelta, timezone
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

IST = timezone(timedelta(hours=5, minutes=30))
now = lambda: datetime.now(IST)
SCHEMA = """
create table if not exists lock(id integer primary key check(id=1), pw_salt blob, pw_key blob, rc_salt blob, rc_key blob, fails integer default 0, until real default 0);
create table if not exists entry(id integer not null, v integer not null, pid integer not null, kind text not null, at text not null, body blob not null, primary key(id, v));
create index if not exists entry_pid on entry(pid, kind);
create table if not exists log(id integer primary key, at text not null, event text not null, pid integer);
create table if not exists draft(k text primary key, at text not null, body blob not null);
create trigger if not exists entry_no_update before update on entry begin select raise(abort, 'entries are permanent'); end;
create trigger if not exists entry_no_delete before delete on entry begin select raise(abort, 'entries are permanent'); end;
create trigger if not exists log_no_update before update on log begin select raise(abort, 'the log is permanent'); end;
create trigger if not exists log_no_delete before delete on log begin select raise(abort, 'the log is permanent'); end;
"""

class Locked(Exception): pass
class Stale(Exception): pass

_kdf_turn = threading.Lock()
def _derive(secret, salt):
    with _kdf_turn:
        return hashlib.scrypt(secret.encode(), salt=salt, n=2**17, r=8, p=1, maxmem=2**28, dklen=32)
def _seal(key, data, aad): n = os.urandom(12); return n + AESGCM(key).encrypt(n, data, aad)
def _open(key, blob, aad): return AESGCM(key).decrypt(blob[:12], blob[12:], aad)
norm_pw = lambda s: unicodedata.normalize('NFC', s)
norm_rc = lambda s: ''.join(c for c in s.upper() if c.isalnum()).replace('0', 'O').replace('1', 'I').replace('8', 'B')

class Vault:
    def __init__(self, path):
        self.path = path; self.cache = {}; self.mutex = threading.RLock()
        with self.db() as d: d.executescript(SCHEMA)

    def db(self):
        d = sqlite3.connect(self.path, timeout=10, factory=_Conn); d.row_factory = sqlite3.Row; return d

    # ---- password, recovery code
    def ready(self):
        with self.db() as d: return d.execute('select 1 from lock').fetchone() is not None

    def _new_recovery(self, d, key):
        code = base64.b32encode(os.urandom(20)).decode(); salt = os.urandom(16)
        d.execute('update lock set rc_salt=?, rc_key=? where id=1', (salt, _seal(_derive(code, salt), key, b'recovery')))
        return '-'.join(code[i:i+4] for i in range(0, 32, 4))

    def _set_password(self, d, key, pw):
        salt = os.urandom(16)
        d.execute('update lock set pw_salt=?, pw_key=?, fails=0, until=0 where id=1', (salt, _seal(_derive(norm_pw(pw), salt), key, b'password')))

    def setup(self, pw):
        key = AESGCM.generate_key(256)
        with self.db() as d:
            d.execute('insert into lock(id) values(1)')   # fails if already set up
            self._set_password(d, key, pw); return key, self._new_recovery(d, key)

    def unlock(self, secret, how='password'):
        """Returns the data key, or None if the secret is wrong. Raises Locked during a waiting period."""
        t = now().timestamp()
        with self.mutex:
            with self.db() as d: r = d.execute('select * from lock').fetchone()
            if r['until'] > t: raise Locked(int(r['until'] - t) + 1)
            col, s = ('pw', norm_pw(secret)) if how == 'password' else ('rc', norm_rc(secret))
            try: key = _open(_derive(s, r[col + '_salt']), r[col + '_key'], how.encode())
            except InvalidTag: key = None
            with self.db() as d:
                f = 0 if key else r['fails'] + 1
                d.execute('update lock set fails=?, until=?', (f, t + min(900, 30 * 2 ** (f - 5)) if f >= 5 else 0))
        self.log('Unlocked' if key else 'Wrong ' + ('password' if how == 'password' else 'recovery code'))
        return key

    def change_password(self, key, pw):
        with self.db() as d: self._set_password(d, key, pw)
        self.log('Password changed')
    def renew_recovery(self, key):
        with self.db() as d: code = self._new_recovery(d, key)
        self.log('New recovery code made'); return code

    # ---- entries
    @staticmethod
    def _aad(i, v, pid, kind, at): return f'{i}|{v}|{pid}|{kind}|{at}'.encode()

    def _read(self, key, r):
        k = (r['id'], r['v'])
        if k not in self.cache: self.cache[k] = json.loads(_open(key, r['body'], self._aad(r['id'], r['v'], r['pid'], r['kind'], r['at'])))
        return {**self.cache[k], 'id': r['id'], 'v': r['v'], 'pid': r['pid'], 'kind': r['kind'], 'at': r['at']}

    def save(self, key, pid, kind, data, id=None, v=0):
        """Adds an entry, or a new version of one. v is the version being replaced; an outdated v raises Stale."""
        with self.mutex, self.db() as d:
            d.execute('begin immediate')
            if id is None: id = d.execute('select coalesce(max(id),0)+1 from entry').fetchone()[0]; v = 0
            else:
                r = d.execute('select max(v) v, pid, kind from entry where id=?', (id,)).fetchone()
                if r['v'] != v: raise Stale
                pid, kind = r['pid'], r['kind']
            if kind == 'patient': pid = id
            at = now().isoformat(timespec='seconds')
            d.execute('insert into entry values(?,?,?,?,?,?)', (id, v+1, pid, kind, at, _seal(key, json.dumps(data).encode(), self._aad(id, v+1, pid, kind, at))))
        self.log(f"{'Changed' if v else 'Added'}: {kind}", pid); return id

    def all(self, key, kind=None, pid=None):
        q, a = 'select e.* from entry e join (select id, max(v) v from entry group by id) m on m.id=e.id and m.v=e.v where 1', []
        if kind: q += ' and e.kind=?'; a.append(kind)
        if pid is not None: q += ' and e.pid=?'; a.append(pid)
        with self.db() as d: return [self._read(key, r) for r in d.execute(q, a).fetchall()]

    def one(self, key, id):
        h = self.history(key, id); return h[-1] if h else None
    def history(self, key, id):
        with self.db() as d: return [self._read(key, r) for r in d.execute('select * from entry where id=? order by v', (id,)).fetchall()]

    # ---- drafts: unfinished typing, kept so an automatic lock never loses a note
    def put_draft(self, key, k, data):
        with self.db() as d: d.execute('replace into draft values(?,?,?)', (k, now().isoformat(timespec='seconds'), _seal(key, json.dumps(data).encode(), k.encode())))
    def get_draft(self, key, k):
        with self.db() as d: r = d.execute('select * from draft where k=?', (k,)).fetchone()
        return json.loads(_open(key, r['body'], k.encode())) if r else None
    def drop_draft(self, k):
        with self.db() as d: d.execute('delete from draft where k=?', (k,))
    def drafts(self):
        with self.db() as d: return [r['k'] for r in d.execute('select k from draft order by at desc')]

    # ---- log, backup
    def log(self, event, pid=None):
        with self.db() as d: d.execute('insert into log(at,event,pid) values(?,?,?)', (now().isoformat(timespec='seconds'), event, pid))
    def read_log(self, n=500):
        with self.db() as d: return d.execute('select * from log order by id desc limit ?', (n,)).fetchall()

    def backup(self, folder, keep=30):
        """Copies the encrypted file, checks the copy, then keeps the newest `keep` automatic copies."""
        os.makedirs(folder, exist_ok=True); stem = os.path.splitext(os.path.basename(self.path))[0]
        out = os.path.join(folder, f"{stem}-{now():%Y-%m-%d-%H%M%S}.db")
        a, b = sqlite3.connect(self.path), sqlite3.connect(out)
        try:
            a.backup(b)
            if b.execute('pragma integrity_check').fetchone()[0] != 'ok': raise IOError('The backup copy is damaged')
        finally: a.close(); b.close()
        old = sorted(f for f in os.listdir(folder) if f.startswith(stem + '-') and f.endswith('.db'))
        for f in old[:-keep]: os.remove(os.path.join(folder, f))
        return out

class _Conn(sqlite3.Connection):
    """sqlite3's own `with` commits but leaves the file open, which blocks copying it on Windows."""
    def __exit__(self, *a):
        try: return super().__exit__(*a)
        finally: self.close()
