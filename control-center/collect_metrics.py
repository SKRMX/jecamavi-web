#!/usr/bin/env python3
"""Private host-side metrics synchronization; never logs keys or customer records."""
import os,json,tempfile,math,urllib.request,urllib.parse
from datetime import datetime,timezone
from pathlib import Path
from metrics import RC_FIELDS
DATA=Path('/var/lib/jecamavi-admin')
PROJECTS={'apordia':'proj066194fa','roadflow':'proj4f0996a7','nerve':'proj8c8e2742','rewindrive':'projac538489','folio':'projdad9d3db'}
def save(app,source,metrics,period):
    payload=dict(app=app,source=source,metrics=metrics,period=period,updated_at=datetime.now(timezone.utc).isoformat())
    fd,tmp=tempfile.mkstemp(dir=DATA,prefix='.'+app+'-')
    try:
        os.fchmod(fd,0o640);os.fchown(fd,0,10001)
        with os.fdopen(fd,'w') as f:json.dump(payload,f)
        os.replace(tmp,DATA/(app+'.'+source+'.json'))
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def revenuecat():
    for app,project in PROJECTS.items():
        key=os.getenv('RC_'+app.upper()+'_KEY') or os.getenv('RC_READ_KEY')
        if not key:print(app+': RevenueCat key pending');continue
        try:
            req=urllib.request.Request('https://api.revenuecat.com/v2/projects/'+project+'/metrics/overview?currency=MXN',headers={'Authorization':'Bearer '+key,'Accept':'application/json'})
            with urllib.request.urlopen(req,timeout=20) as response:doc=json.load(response)
            if doc.get('currency')!='MXN':raise ValueError('unexpected currency')
            m={x['id']:x['value'] for x in doc['metrics'] if x['id'] in RC_FIELDS and isinstance(x.get('value'),(int,float)) and not isinstance(x['value'],bool) and math.isfinite(x['value']) and x['value']>=0}
            if not m:raise ValueError('empty metrics')
            save(app,'revenuecat',m,'P28D / P0D');print(app+': RevenueCat updated')
        except Exception as exc:print(app+': RevenueCat not updated ('+type(exc).__name__+')')
if __name__=='__main__':revenuecat()
