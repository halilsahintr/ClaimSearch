"""Local account, preferences, saved papers and moderated requests."""
from __future__ import annotations
import hashlib, hmac, json, os, secrets, sqlite3, time, re
from contextlib import contextmanager
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from typing import Literal

ROOT=Path(__file__).resolve().parents[1]
router=APIRouter(prefix="/api/account")
COOKIE="claimsearch_session_v7"
LIFETIME=30*24*3600
THEMES=("light","dark","ocean","forest","system")
def db_path(): return Path(os.environ.get("CLAIMSEARCH_ACCOUNT_DB",ROOT/"data/accounts_v7.sqlite3"))
@contextmanager
def database():
    path=db_path(); path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=10)
    try:
      with db:
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=10000")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, display TEXT NOT NULL, password TEXT NOT NULL, recovery TEXT NOT NULL, theme TEXT NOT NULL DEFAULT 'ocean', language TEXT NOT NULL DEFAULT 'tr');
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, uid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS saved(uid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, doc_id TEXT NOT NULL, payload TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(uid,doc_id));
        CREATE TABLE IF NOT EXISTS suggestions(id TEXT PRIMARY KEY, uid INTEGER REFERENCES users(id) ON DELETE SET NULL, topic TEXT NOT NULL, detail TEXT NOT NULL, link TEXT NOT NULL, created INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'pending');
        CREATE TABLE IF NOT EXISTS attempts(bucket TEXT NOT NULL, stamp INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS attempts_bucket ON attempts(bucket,stamp);
        """)
        yield db
    finally:db.close()
def digest(value):return hashlib.sha256(value.encode()).hexdigest()
def hash_password(value):
    salt=secrets.token_bytes(16)
    key=hashlib.pbkdf2_hmac("sha256",value.encode(),salt,600000)
    return salt.hex()+":"+key.hex()
def verify_password(value,encoded):
    salt,key=encoded.split(":")
    check=hashlib.pbkdf2_hmac("sha256",value.encode(),bytes.fromhex(salt),600000)
    return hmac.compare_digest(check.hex(),key)
_DUMMY="0"*32+":"+"0"*64
def now():return int(time.time())
def normalized(name):
    s=name.strip().lower()
    if not re.fullmatch(r"[a-z0-9_.-]{3,32}",s):raise HTTPException(400,"invalid_username")
    return s
def throttle(request,action,max_count,window=900):
    host=request.client.host if request.client else "unknown"
    bucket=digest(host+"|"+action)
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM attempts WHERE stamp<?",(now()-86400,))
        if db.execute("SELECT count(*) FROM attempts WHERE bucket=? AND stamp>?",(bucket,now()-window)).fetchone()[0]>=max_count:raise HTTPException(429,"rate_limit")
        db.execute("INSERT INTO attempts VALUES(?,?)",(bucket,now()))
def identity(request,required=True):
    token=request.cookies.get(COOKIE,"")
    if token and len(token)<=128:
        with database() as db:
            user=db.execute("SELECT u.* FROM sessions s JOIN users u ON u.id=s.uid WHERE s.token=? AND s.expires>?",(digest(token),now())).fetchone()
            if user:return dict(user)
    if required:raise HTTPException(401,"login_required")
    return None
def public(u):
    from .translation import LANGUAGES
    result={k:u[k] for k in ("username","display","theme","language")}
    if result["language"] not in LANGUAGES:result["language"]="tr"
    return result
def session(response,uid):
    token=secrets.token_urlsafe(32)
    with database() as db:
        db.execute("DELETE FROM sessions WHERE expires<=?",(now(),))
        db.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),uid,now()+LIFETIME))
    response.set_cookie(COOKIE,token,max_age=LIFETIME,httponly=True,samesite="strict",secure=os.getenv("CLAIMSEARCH_SECURE_COOKIE")=="1",path="/")
def revoke(request):
    token=request.cookies.get(COOKIE,"")
    if token:
        with database() as db:db.execute("DELETE FROM sessions WHERE token=?",(digest(token),))
def recovery_code():return secrets.token_urlsafe(24)
class Register(BaseModel):
    username:str=Field(min_length=3,max_length=32)
    display:str=Field(min_length=1,max_length=80)
    password:str=Field(min_length=12,max_length=128)
class Login(BaseModel):
    username:str=Field(min_length=3,max_length=32)
    password:str=Field(min_length=1,max_length=128)
class Reset(BaseModel):
    username:str=Field(min_length=3,max_length=32)
    recovery:str=Field(min_length=20,max_length=100)
    password:str=Field(min_length=12,max_length=128)
class Preferences(BaseModel):
    theme:Literal["light","dark","ocean","forest","system"]
    language:str=Field(min_length=2,max_length=20)
    display:str|None=Field(default=None,min_length=1,max_length=80)
class Suggestion(BaseModel):
    topic:str=Field(min_length=3,max_length=1000)
    detail:str=Field(default="",max_length=2000)
    link:str=Field(default="",max_length=500)
@router.post("/register")
def register(req:Register, request:Request,response:Response):
    throttle(request,"register",6,3600)
    username=normalized(req.username); display=req.display.strip()
    if not display:raise HTTPException(400,"invalid_display")
    code=recovery_code()
    try:
        with database() as db:
            cursor=db.execute("INSERT INTO users(username,display,password,recovery,theme) VALUES(?,?,?,?,'ocean')",(username,display,hash_password(req.password),digest(code)))
            uid=cursor.lastrowid
            u=db.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
    except sqlite3.IntegrityError:raise HTTPException(409,"username_taken")
    revoke(request);session(response,uid)
    return {"user":public(u),"recovery_code":code}
@router.post("/login")
def login(req:Login, request:Request,response:Response):
    throttle(request,"login",12)
    username=normalized(req.username)
    with database() as db:u=db.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
    ok=verify_password(req.password,u["password"] if u else _DUMMY)
    if not u or not ok:raise HTTPException(401,"invalid_credentials")
    revoke(request);session(response,u["id"])
    return {"user":public(u)}
@router.post("/reset")
def reset(req:Reset,request:Request,response:Response):
    throttle(request,"reset",8)
    username=normalized(req.username); code=recovery_code()
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        u=db.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        if not u or not hmac.compare_digest(u["recovery"],digest(req.recovery.strip())):raise HTTPException(401,"invalid_recovery")
        db.execute("UPDATE users SET password=?,recovery=? WHERE id=?",(hash_password(req.password),digest(code),u["id"]))
        db.execute("DELETE FROM sessions WHERE uid=?",(u["id"],))
    session(response,u["id"])
    return {"user":public(u),"recovery_code":code}
@router.get("/me")
def me(request:Request):
    u=identity(request,False);return {"user":public(u) if u else None}
@router.post("/logout")
def logout(request:Request,response:Response):
    revoke(request);response.delete_cookie(COOKIE,path="/");return {"ok":True}
@router.put("/preferences")
def preferences(req:Preferences,request:Request):
    u=identity(request)
    from .translation import LANGUAGES
    if req.language not in LANGUAGES:raise HTTPException(400,"invalid_language")
    display=(req.display or u["display"]).strip()
    if not display:raise HTTPException(400,"invalid_display")
    with database() as db:
        db.execute("UPDATE users SET theme=?,language=?,display=? WHERE id=?",(req.theme,req.language,display,u["id"]))
        u=db.execute("SELECT * FROM users WHERE id=?",(u["id"],)).fetchone()
    return {"user":public(u)}
@router.get("/saved")
def saved(request:Request):
    u=identity(request)
    with database() as db:rows=db.execute("SELECT payload FROM saved WHERE uid=? ORDER BY created DESC",(u["id"],)).fetchall()
    return {"papers":[json.loads(r["payload"]) for r in rows]}
@router.put("/saved/{doc_id}")
def save(doc_id:str,request:Request):
    u=identity(request)
    from .api import engine,live_store
    if len(doc_id)>100:raise HTTPException(400,"invalid_paper")
    try:
        if doc_id.startswith("live-"):doc=live_store().paper(doc_id)
        else:
            raw=engine().by_id.get(int(doc_id))
            doc={"doc_id":raw["doc_id"],"title":raw["title"],"abstract":" ".join(raw["abstract"])} if raw else None
    except (ValueError,TypeError):doc=None
    if not doc:raise HTTPException(404,"paper_not_found")
    doc_id=str(doc["doc_id"])
    with database() as db:
        if db.execute("SELECT count(*) FROM saved WHERE uid=?",(u["id"],)).fetchone()[0]>=2000 and not db.execute("SELECT 1 FROM saved WHERE uid=? AND doc_id=?",(u["id"],str(doc_id))).fetchone():raise HTTPException(400,"save_limit")
        db.execute("INSERT OR REPLACE INTO saved VALUES(?,?,?,?)",(u["id"],str(doc_id),json.dumps(doc,ensure_ascii=False),now()))
    return {"paper":doc}
@router.delete("/saved/{doc_id}")
def unsave(doc_id:str,request:Request):
    u=identity(request)
    with database() as db:db.execute("DELETE FROM saved WHERE uid=? AND doc_id=?",(u["id"],doc_id))
    return {"ok":True}
@router.post("/suggestions")
def suggest(req:Suggestion,request:Request):
    throttle(request,"suggest",8,3600);u=identity(request,False)
    topic=req.topic.strip(); detail=req.detail.strip();link=req.link.strip()
    if len(topic)<3:raise HTTPException(400,"invalid_topic")
    if link:
        from urllib.parse import urlsplit
        parsed=urlsplit(link)
        if parsed.scheme not in ("https","http") or not parsed.hostname or parsed.username or parsed.password:raise HTTPException(400,"invalid_link")
    rid=secrets.token_hex(8)
    with database() as db:db.execute("INSERT INTO suggestions(id,uid,topic,detail,link,created) VALUES(?,?,?,?,?,?)",(rid,u["id"] if u else None,topic,detail,link,now()))
    return {"id":rid,"status":"pending"}
@router.get("/suggestions")
def my_suggestions(request:Request):
    u=identity(request)
    with database() as db:rows=db.execute("SELECT id,topic,detail,link,created,status FROM suggestions WHERE uid=? ORDER BY created DESC",(u["id"],)).fetchall()
    return {"requests":[dict(r) for r in rows]}
