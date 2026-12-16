#!/usr/bin/env python3
"""Host-side collectors. Run on the VPS; never copy private records to Git or logs."""
import json, os, subprocess, tempfile
from pathlib import Path
from datetime import datetime, timezone
from collect_folio import collect

DATA=Path('/var/lib/jecamavi-admin')
QUERIES={
'apordia':('apordia-postgres-prod',"""
SELECT json_build_object('users',COALESCE(json_agg(json_build_object(
'name',u.display_name,'email',u.email,'created_at',u.created_at,
'provider',(SELECT string_agg(DISTINCT a.provider, ', ') FROM auth_identities a WHERE a.user_id=u.id),
'plan',CASE WHEN s.is_premium AND (s.expires_at IS NULL OR s.expires_at>now()) THEN 'Premium registrado' ELSE NULL END)), '[]'::json),'accounts',count(*))
FROM app_users u LEFT JOIN user_subscriptions s ON s.user_id=u.id;
"""),
'roadflow':('roadflow_v2_postgres',"""
SELECT json_build_object('users',COALESCE(json_agg(json_build_object(
'name',u.full_name,'email',u.email,'created_at',u.created_at,
'provider',(SELECT string_agg(DISTINCT a.provider, ', ') FROM auth_identities a WHERE a.user_id=u.id),
'plan',CASE WHEN u.is_pro THEN 'Pro registrado' ELSE NULL END)), '[]'::json),'accounts',count(*))
FROM users u;
""")
}
NERVE_QUERY="""
SELECT json_build_object('users',COALESCE(json_agg(json_build_object(
'name',concat_ws(' ',first_name,last_name),'email',email,'created_at',created_at,'role',role)), '[]'::json),'accounts',count(*))
FROM public.users WHERE role IN ('admin','doctor','receptionist','superadmin');
"""
def run(args,sql=None):
    return subprocess.run(args,input=sql,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=60).stdout
def save(app,payload,source):
    payload.update(app=app,source=source,updated_at=datetime.now(timezone.utc).isoformat())
    fd,tmp=tempfile.mkstemp(dir=DATA,prefix='.'+app+'-')
    try:
        os.fchmod(fd,0o640);os.fchown(fd,0,10001)
        with os.fdopen(fd,'w') as f:json.dump(payload,f,ensure_ascii=False)
        os.replace(tmp,DATA/(app+'.json'))
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def pg(container,sql):
    return json.loads(run(['docker','exec','-i',container,'sh','-c',
        'export PGOPTIONS="-c default_transaction_read_only=on -c statement_timeout=10000"; exec psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "${POSTGRES_DB:-$POSTGRES_USER}"'],sql))
def main():
    # Only explicit production names; never use staging or demo containers.
    tasks={}
    def folio():
        path=run(['docker','inspect','--format','{{range .Mounts}}{{if eq .Destination "/data"}}{{.Source}}{{end}}{{end}}','folio-web-1']).strip()
        if not path.startswith('/'):raise ValueError('Folio mount not verified')
        return collect(Path(path)/'agenda.sqlite')
    tasks['folio']=(folio,'Folio SQLite · solo lectura')
    for app,(container,query) in QUERIES.items():
        tasks[app]=(lambda c=container,q=query:pg(c,q),'PostgreSQL producción · solo lectura')
    # The exact database must be supplied by the operator after checking the deployed schema.
    if os.getenv('JECAMAVI_NERVE_DB'):
        name=os.environ['JECAMAVI_NERVE_DB']
        tasks['nerve']=(lambda:json.loads(run(['runuser','-u','postgres','--','env','PGOPTIONS=-c default_transaction_read_only=on -c statement_timeout=10000','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-d',name],NERVE_QUERY)),'NERVE · cuentas profesionales')
    for app,(fn,source) in tasks.items():
        try:save(app,fn(),source);print(app+': actualizado')
        except Exception as exc:print(app+': no actualizado ('+type(exc).__name__+'); comprobar esquema y conexión')
if __name__=='__main__':main()
