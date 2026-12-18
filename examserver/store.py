"""SQLite WAL persistence. SAVE/SUBMIT ACKs are sent only after commit."""
import sqlite3, threading, time, json
from contextlib import contextmanager
class Store:
    def __init__(self,path):
        self.path=path; self.lock=threading.RLock(); self._init()
    def connect(self):
        c=sqlite3.connect(self.path,timeout=30,isolation_level=None,check_same_thread=False)
        c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA busy_timeout=30000")
        return c
    @contextmanager
    def connection(self):
        """Yield a SQLite connection and always close it (important on Windows)."""
        c = self.connect()
        try:
            yield c
        finally:
            c.close()

    def close(self):
        """Compatibility hook; Store does not keep a persistent connection open."""
        return None

    def _init(self):
        with self.lock, self.connection() as c:
            c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=FULL")
            c.executescript("""CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, student TEXT NOT NULL, started REAL NOT NULL, deadline REAL NOT NULL, submitted INTEGER NOT NULL DEFAULT 0, submitted_at REAL);
            CREATE TABLE IF NOT EXISTS answers(id INTEGER PRIMARY KEY, token TEXT NOT NULL REFERENCES sessions(token), question_id TEXT NOT NULL, client_seq INTEGER NOT NULL, answer TEXT NOT NULL, saved_at REAL NOT NULL, UNIQUE(token,client_seq), UNIQUE(token,question_id,client_seq));
            CREATE INDEX IF NOT EXISTS idx_answers_token ON answers(token);
            CREATE TABLE IF NOT EXISTS submissions(token TEXT PRIMARY KEY REFERENCES sessions(token), payload TEXT NOT NULL, submitted_at REAL NOT NULL);""")
    def create_session(self,token,student,seconds):
        now=time.time()
        with self.lock,self.connection() as c:
            c.execute("INSERT INTO sessions(token,student,started,deadline) VALUES(?,?,?,?)",(token,student,now,now+seconds))
            return dict(c.execute("SELECT * FROM sessions WHERE token=?",(token,)).fetchone())
    def session(self,token):
        with self.lock,self.connection() as c:
            r=c.execute("SELECT * FROM sessions WHERE token=?",(token,)).fetchone(); return dict(r) if r else None
    def save(self,token,qid,seq,answer):
        now=time.time()
        with self.lock,self.connection() as c:
            c.execute("BEGIN IMMEDIATE")
            s=c.execute("SELECT deadline,submitted FROM sessions WHERE token=?",(token,)).fetchone()
            if not s: c.rollback(); raise ValueError("unknown session")
            if s['submitted'] or now>s['deadline']: c.rollback(); raise ValueError("exam is closed")
            old=c.execute("SELECT question_id,answer FROM answers WHERE token=? AND client_seq=?",(token,seq)).fetchone()
            if old:
                c.commit(); return {"seq":seq,"duplicate":True,"question_id":old['question_id']}
            c.execute("INSERT INTO answers(token,question_id,client_seq,answer,saved_at) VALUES(?,?,?,?,?)",(token,qid,seq,str(answer),now))
            c.commit() # FULL synchronous: durable commit before caller ACK
            return {"seq":seq,"duplicate":False,"question_id":qid}
    def answers(self,token):
        with self.lock,self.connection() as c:
            return [dict(r) for r in c.execute("SELECT question_id,client_seq,answer,saved_at FROM answers WHERE token=? ORDER BY client_seq",(token,))]
    def submit(self,token,payload):
        now=time.time(); raw=json.dumps(payload,separators=(",",":"),ensure_ascii=False)
        with self.lock,self.connection() as c:
            c.execute("BEGIN IMMEDIATE")
            s=c.execute("SELECT submitted FROM sessions WHERE token=?",(token,)).fetchone()
            if not s: c.rollback(); raise ValueError("unknown session")
            existing=c.execute("SELECT submitted_at FROM submissions WHERE token=?",(token,)).fetchone()
            if existing: c.commit(); return {"duplicate":True,"submitted_at":existing['submitted_at']}
            c.execute("INSERT INTO submissions(token,payload,submitted_at) VALUES(?,?,?)",(token,raw,now))
            c.execute("UPDATE sessions SET submitted=1,submitted_at=? WHERE token=?",(now,token)); c.commit()
            return {"duplicate":False,"submitted_at":now}
    def stats(self):
        with self.lock,self.connection() as c:
            return {"sessions":c.execute("SELECT COUNT(*) FROM sessions").fetchone()[0],"answers":c.execute("SELECT COUNT(*) FROM answers").fetchone()[0],"submissions":c.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]}
