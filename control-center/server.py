#!/usr/bin/env python3
"""Jecamavi private administration panel. Python 3.10+, standard library only."""
import hashlib, hmac, json, os, secrets, threading, time
from datetime import datetime, timezone
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, parse_qs
from metrics import load_metrics, registrations, parse_date
from datetime import timedelta
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parent
DATA=Path(os.getenv('JECAMAVI_DATA','/var/lib/jecamavi-admin'))
APPS={'folio':'Folio','nerve':'NERVE Health Systems','roadflow':'RoadFlow','rewindrive':'Rewindrive','apordia':'Apordia','pulso':'Pulso Club','cunning':'Cunning Clothes','sticki':'Sticki'}
COOKIE='__Host-jecamavi-admin'
DURATION=8*3600
LOCK=threading.Lock(); ATTEMPTS=[]; SESSIONS={}

def password_hash(password, salt=None):
    salt=salt or secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600000,dklen=32)
    return salt.hex()+':'+digest.hex()

def verify_password(password, stored):
    try: return hmac.compare_digest(password_hash(password,bytes.fromhex(stored.split(':')[0])),stored)
    except (ValueError,TypeError): return False

def issue(secret, now=None):
    now=int(time.time()) if now is None else now
    value=str(now+DURATION)+'.'+secrets.token_hex(16)
    return value+'.'+hmac.new(secret,value.encode(),hashlib.sha256).hexdigest()

def valid(token,secret,now=None):
    try:
        expiry,nonce,signature=token.split('.')
        now=int(time.time()) if now is None else now
        return now<int(expiry)<=now+DURATION and hmac.compare_digest(signature,hmac.new(secret,(expiry+'.'+nonce).encode(),hashlib.sha256).hexdigest())
    except (ValueError,AttributeError): return False

def load_sources(data=DATA):
    result=[]
    for key,name in APPS.items():
        base={'id':key,'name':name,'status':'Pendiente de conectar','updated_at':None,'accounts':None,'subscriptions':None,'downloads':None,'revenue_mxn':None,'users':[],'source':None}
        try:
            payload=json.loads((data/(key+'.json')).read_text())
            if payload.get('app')!=key: raise ValueError('wrong source')
            for field in ('accounts','subscriptions','downloads','revenue_mxn'):
                val=payload.get(field)
                if isinstance(val,(int,float)) and not isinstance(val,bool) and val>=0:base[field]=val
            base['updated_at']=payload.get('updated_at'); base['source']=payload.get('source')
            updated=datetime.fromisoformat(base['updated_at'].replace('Z','+00:00'))
            base['status']='Conectado' if (datetime.now(timezone.utc)-updated).total_seconds()<900 else 'Datos anteriores'
            # Explicit administrative account fields only. NERVE must have a doctor/clinic/admin role.
            for u in payload.get('users',[]):
                if key=='nerve' and u.get('role') not in ('doctor','clinic','staff','admin','receptionist','superadmin'):continue
                row={k:u.get(k) for k in ('name','email','provider','created_at','plan','role','test')}
                base['users'].append(row)
        except (OSError,ValueError,TypeError,AttributeError,KeyError):
            base={'id':key,'name':name,'status':'Pendiente de conectar','updated_at':None,'accounts':None,'subscriptions':None,'downloads':None,'revenue_mxn':None,'users':[],'source':None}
        result.append(base)
    return result

def overview(sources):
    return [dict((k,v) for k,v in source.items() if k!='users') for source in sources]

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_body(self,status,body,typ='application/json',cookie=None):
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','private, no-store'); self.send_header('X-Robots-Tag','noindex,nofollow');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(body)
    def json(self,status,body,cookie=None):self.send_body(status,json.dumps(body,ensure_ascii=False).encode(),'application/json; charset=utf-8',cookie)
    def authorized(self):
        try:
            jar=SimpleCookie();jar.load(self.headers.get('Cookie',''));token=jar[COOKIE].value
            with LOCK:return token in SESSIONS and valid(token,self.server.secret)
        except (KeyError,ValueError):return False
    def static(self,name,typ):self.send_body(200,(ROOT/'static'/name).read_bytes(),typ)
    def do_GET(self):
        url=urlsplit(self.path);path=url.path
        if path=='/health':return self.json(200,{'status':'ok'})
        if path in ('/style.css','/app.js','/manifest.webmanifest','/icon.svg'):
            return self.static(path[1:],{'/style.css':'text/css','/app.js':'application/javascript','/manifest.webmanifest':'application/manifest+json','/icon.svg':'image/svg+xml'}[path])
        if path=='/':return self.static('index.html' if self.authorized() else 'login.html','text/html; charset=utf-8')
        if not self.authorized():return self.json(403,{'error':'Acceso privado'})
        if path=='/api/overview':
            apps=overview(load_sources(self.server.data))
            for a in apps:a['external']=load_metrics(self.server.data,a['id'])
            return self.json(200,{'apps':apps})
        if path=='/api/growth':
            q=parse_qs(url.query);app=q.get('app',['all'])[0]
            days=q.get('days',['30'])[0]
            if app not in ('all',*APPS) or days not in ('7','30','90'):return self.json(400,{'error':'Filtro inválido'})
            return self.json(200,registrations(load_sources(self.server.data),app,int(days)))
        if path=='/api/users':
            q=parse_qs(url.query);app=q.get('app',['all'])[0];term=q.get('q',[''])[0].casefold()[:120]
            try:offset=max(0,int(q.get('offset',['0'])[0]))
            except ValueError:offset=0
            kind=q.get('kind',['all'])[0];days=q.get('days',['all'])[0]
            if kind not in ('all','paid','unknown','test','professional') or days not in ('all','7','30','90'):return self.json(400,{'error':'Filtro inválido'})
            end=datetime.now(ZoneInfo('America/Mexico_City')).date()
            start=end-timedelta(days=int(days)-1) if days!='all' else None
            rows=[]
            for source in load_sources(self.server.data):
                if app not in ('all',source['id']):continue
                for user in source['users']:
                    if kind=='paid' and user.get('plan') not in ('Premium registrado','Pro registrado'):continue
                    if kind=='unknown' and user.get('plan'):continue
                    if kind=='test' and not user.get('test'):continue
                    if kind=='professional' and source['id']!='nerve':continue
                    d=parse_date(user.get('created_at'))
                    if start and (not d or not start<=d<=end):continue
                    if term and term not in ' '.join(str(user.get(k) or '') for k in ('name','email','provider')).casefold():continue
                    rows.append(dict(user,app=source['name']))
            rows.sort(key=lambda u:str(u.get('created_at') or ''),reverse=True)
            return self.json(200,{'users':rows[offset:offset+50],'total':len(rows),'offset':offset,'limit':50})
        return self.json(404,{'error':'No encontrado'})
    def do_POST(self):
        # Only requests initiated by this origin. Never trust client-provided forwarded headers.
        if self.headers.get('Origin')!=self.server.origin:return self.json(403,{'error':'Origen no autorizado'})
        if self.path=='/api/logout':
            jar=SimpleCookie();jar.load(self.headers.get('Cookie',''))
            with LOCK:
                if COOKIE in jar:SESSIONS.pop(jar[COOKIE].value,None)
            return self.json(200,{'ok':True},COOKIE+'=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict')
        if self.path!='/api/login':return self.json(404,{'error':'No encontrado'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096:return self.json(400,{'error':'Solicitud inválida'})
            p=json.loads(self.rfile.read(size));password=p.get('password','');username=p.get('username','')
            if not isinstance(password,str) or len(password)>256 or not isinstance(username,str) or len(username)>128:raise ValueError()
        except (ValueError,TypeError,AttributeError):return self.json(400,{'error':'Solicitud inválida'})
        with LOCK:
            now=time.time();ATTEMPTS[:]=[v for v in ATTEMPTS if now-v<300]
            if len(ATTEMPTS)>=10:return self.json(429,{'error':'Demasiados intentos. Intenta más tarde.'})
            ATTEMPTS.append(now)
        password_ok=verify_password(password,self.server.password_hash)
        if not hmac.compare_digest(username.encode(),self.server.username.encode()) or not password_ok:return self.json(401,{'error':'Credenciales incorrectas'})
        with LOCK:ATTEMPTS.clear()
        token=issue(self.server.secret)
        with LOCK:
            for old in list(SESSIONS):
                if not valid(old,self.server.secret):SESSIONS.pop(old,None)
            if len(SESSIONS)>=32:SESSIONS.pop(next(iter(SESSIONS)))
            SESSIONS[token]=True
        return self.json(200,{'ok':True},COOKIE+'='+token+'; Path=/; Max-Age='+str(DURATION)+'; HttpOnly; Secure; SameSite=Strict')

def main():
    import sys,getpass
    if '--configure' in sys.argv:
        username=input('Usuario de administración: ').strip()
        if not username or len(username)>128 or not all(c.isascii() and (c.isalnum() or c in '_.-') for c in username):raise SystemExit('Usuario inválido')
        password=getpass.getpass('Contraseña de administrador (mínimo 12 caracteres): ')
        if len(password)<12 or password!=getpass.getpass('Confirma contraseña: '):raise SystemExit('Contraseña insuficiente o distinta')
        dest=Path(sys.argv[sys.argv.index('--configure')+1]);fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write('JECAMAVI_USERNAME='+username+'\nJECAMAVI_PASSWORD_HASH='+password_hash(password)+'\nJECAMAVI_SESSION_SECRET='+secrets.token_hex(32)+'\nJECAMAVI_ORIGIN=https://admin.jecamavi.com\n')
        print('Configuración privada creada; no se imprimieron credenciales.');return
    stored=os.environ['JECAMAVI_PASSWORD_HASH'];secret=bytes.fromhex(os.environ['JECAMAVI_SESSION_SECRET']);origin=os.environ.get('JECAMAVI_ORIGIN','https://admin.jecamavi.com')
    if len(secret)<32:raise SystemExit('Se requiere una clave de sesión de 32 bytes o más')
    server=ThreadingHTTPServer((os.getenv('JECAMAVI_BIND','127.0.0.1'),int(os.getenv('JECAMAVI_PORT','3680'))),Handler);server.secret=secret;server.username=os.environ['JECAMAVI_USERNAME'];server.password_hash=stored;server.origin=origin;server.data=DATA;server.serve_forever()
if __name__=='__main__':main()
