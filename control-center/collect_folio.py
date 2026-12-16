#!/usr/bin/env python3
"""Read-only Folio adapter. Run under an account with narrowly scoped DB read access."""
import argparse,json,sqlite3,os,tempfile
from pathlib import Path
from datetime import datetime,timezone

def iso(ms):
    try:return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat()
    except (ValueError,TypeError,OverflowError):return None

def collect(db_path):
    uri=Path(db_path).resolve().as_uri()+'?mode=ro'
    db=sqlite3.connect(uri,uri=True,timeout=5);db.row_factory=sqlite3.Row
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        owners=db.execute('SELECT id,name,created FROM owners').fetchall()
        identities={}
        for row in db.execute('SELECT owner,provider,email,display_name FROM authkit_identities'):
            identities.setdefault(row['owner'],[]).append(row)
        tests=set(os.getenv('FOLIO_TEST_ACCOUNTS','').split(','))
        users=[]
        for owner in owners:
            ids=identities.get(owner['id'],[]);identity=next((i for i in ids if i['email']),ids[0] if ids else None)
            name=(identity['display_name'] or None) if identity else (owner['name'] if not str(owner['name']).startswith('social_') else None)
            users.append({'name':name,'email':identity['email'] if identity else None,'provider':', '.join(sorted(set(i['provider'] for i in ids))) if ids else 'Correo/usuario','created_at':iso(owner['created']),'plan':None,'test':owner['id'] in tests})
        return {'app':'folio','updated_at':datetime.now(timezone.utc).isoformat(),'source':'Folio SQLite · solo lectura','accounts':len(owners),'subscriptions':None,'downloads':None,'revenue_mxn':None,'users':users}
    finally:db.close()

def write(payload,dest):
    dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=dest.parent,prefix='.folio-');os.fchmod(fd,0o640)
    with os.fdopen(fd,'w') as f:json.dump(payload,f,ensure_ascii=False)
    os.replace(tmp,dest)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--db',required=True);p.add_argument('--output',required=True);a=p.parse_args();write(collect(a.db),a.output)
