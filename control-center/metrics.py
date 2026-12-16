"""Aggregate metrics only; keep external reports separate from account snapshots."""
import json, math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

RC_FIELDS={'active_trials','active_subscriptions','mrr','revenue','new_customers','active_users'}
def load_metrics(data, app):
    result={}
    for source,fields in [('revenuecat',RC_FIELDS),('apple',{'app_units_28d','redownloads_28d'}),('commerce',{'orders_28d','revenue_28d_mxn'})]:
        try:
            doc=json.loads((Path(data)/(app+'.'+source+'.json')).read_text())
            if doc.get('app')!=app or doc.get('source')!=source:continue
            stamp=datetime.fromisoformat(doc['updated_at'].replace('Z','+00:00'))
            age=(datetime.now(timezone.utc)-stamp).total_seconds()
            if age < -300:continue
            vals={}
            for k in fields:
                v=doc.get('metrics',{}).get(k)
                if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v>=0:vals[k]=v
            result[source]={'metrics':vals,'updated_at':stamp.isoformat(),'stale':age>86400,'period':doc.get('period')}
        except (OSError,ValueError,TypeError,KeyError,AttributeError):pass
    return result
def parse_date(value):
    try:
        d=datetime.fromisoformat(str(value).replace('Z','+00:00'))
        if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
        return d.astimezone(ZoneInfo('America/Mexico_City')).date()
    except (TypeError,ValueError,OverflowError):return None
def registrations(sources, app='all', days=30, now=None):
    end=now or datetime.now(ZoneInfo('America/Mexico_City')).date()
    start=end-timedelta(days=days-1)
    connected=[s for s in sources if app in ('all',s['id']) and s['accounts'] is not None]
    buckets={str(start+timedelta(days=i)):0 for i in range(days)}
    missing=0
    for s in connected:
        for u in s['users']:
            d=parse_date(u.get('created_at'))
            if not d:missing+=1
            elif start<=d<=end:buckets[str(d)]+=1
    return {'series':[{'date':k,'count':v if connected else None} for k,v in buckets.items()],
            'total':sum(buckets.values()) if connected else None,'sources':len(connected),'missing_dates':missing,'timezone':'America/Mexico_City'}
