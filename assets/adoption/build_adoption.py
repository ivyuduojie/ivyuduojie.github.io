#!/usr/bin/env python3
"""Reproduce the aggregate report from the unchanged UCI OULAD zip (CC BY 4.0).
Usage: python build_adoption.py original.zip [output_directory]
Requires pandas. Raw learner IDs are used only in memory and temporary SQLite.
Published files contain aggregate counts, never learner identifiers or attributes.
"""
import sys, zipfile, sqlite3, hashlib, json
from pathlib import Path
import pandas as pd
import numpy as np
from collections import defaultdict
src=Path(sys.argv[1]); dest=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
dest.mkdir(parents=True,exist_ok=True); z=zipfile.ZipFile(src)
key=['code_module','code_presentation','id_student']
group=['module','presentation','region']
def read(name,**kw):
    return pd.read_csv(z.open(name+'.csv'),na_values=['?'],**kw)
s=read('studentInfo',usecols=key+['region','final_result']); r=read('studentRegistration')
assert not s.duplicated(key).any() and not r.duplicated(key).any()
courses=read('courses')
vr=read('vle',usecols=['code_module','code_presentation','id_site','activity_type'])
assert not vr.duplicated(['code_module','code_presentation','id_site']).any()
r['date_registration']=pd.to_numeric(r.date_registration,errors='coerce')
r['date_unregistration']=pd.to_numeric(r.date_unregistration,errors='coerce')
eligible=r[(r.date_registration<=0)&((r.date_unregistration.isna())|(r.date_unregistration>=0))].copy()
eligible=eligible.merge(s[key],on=key,validate='one_to_one')
eligible=eligible[key+['date_registration','date_unregistration']]
# All observed positive clicks retained for audit, but first 12 weeks after start
# and on/before known withdrawal are the scope of weekly engagement metrics.
activity_parts=[]
feature_parts=[]
total_rows=0; scoped_rows=0; scoped_clicks=0
for chunk in pd.read_csv(z.open('studentVle.csv'),chunksize=750000,na_values=['?']):
    total_rows+=len(chunk)
    c=chunk[(chunk.date>=0)&(chunk.date<84)&(chunk.sum_click>0)]
    c=c.merge(eligible,on=key,how='inner',validate='many_to_one')
    c=c[c.date_unregistration.isna()|(c.date<=c.date_unregistration)]
    scoped_rows+=len(c); scoped_clicks+=int(c.sum_click.sum())
    c['week']=(c.date//7+1).astype(int)
    w=c.groupby(key+['week']).sum_click.sum().unstack(fill_value=0)
    w=w.reindex(columns=range(1,13),fill_value=0);w.columns=['w'+str(i) for i in range(1,13)]
    f=c.groupby(key).date.min().rename('first_day')
    w=w.join(f);w['clicks28']=w[['w1','w2','w3','w4']].sum(axis=1)
    activity_parts.append(w.reset_index())
    a=c[c.date<28].merge(vr,on=['code_module','code_presentation','id_site'],how='left',validate='many_to_one')
    a['activity_type']=a.activity_type.fillna('unknown')
    feature_parts.append(a[key+['activity_type']].drop_duplicates())
    print('read',total_rows,flush=True)
act=pd.concat(activity_parts).groupby(key).agg({**{'w'+str(i):'sum' for i in range(1,13)},'clicks28':'sum','first_day':'min'}).reset_index()
for i in range(1,13):act['w'+str(i)]=(act['w'+str(i)]>0).astype(int)
act['active28']=(act.clicks28>0).astype(int)
db=sqlite3.connect(':memory:')
s.to_sql('student_info',db,index=False);r.to_sql('registration',db,index=False);act.to_sql('activity',db,index=False)
db.executescript((Path(__file__).parent/'cohort_metrics.sql').read_text())
facts=pd.read_sql('SELECT * FROM cohort_fact',db)
summary=pd.read_sql('SELECT * FROM cohort_summary ORDER BY presentation,module,region',db)
weekly=pd.read_sql('SELECT module,presentation,region,'+','.join([f'SUM(CASE WHEN eligible=1 THEN w{i} ELSE 0 END) AS active_w{i},SUM(CASE WHEN eligible=1 AND w1=1 THEN w{i} ELSE 0 END) AS retention_w{i}' for i in range(1,13)])+' FROM cohort_fact GROUP BY module,presentation,region',db)
f=pd.concat(feature_parts).drop_duplicates().merge(s[key+['region']],on=key,validate='many_to_one')
features=f.groupby(['code_module','code_presentation','region','activity_type']).size().rename('users').reset_index().rename(columns={'code_module':'module','code_presentation':'presentation'})
features=features.sort_values(['module','presentation','region','activity_type'])
weekly=weekly.merge(summary[group+['eligible','activated']],on=group,validate='one_to_one')
report=summary.merge(weekly.drop(columns=['eligible','activated']),on=group,validate='one_to_one').sort_values(group)
assert len(facts)==len(s)==32593
assert total_rows==10655280
assert int(report.registrations.sum())==len(s)
assert (report.activated<=report.adopted28).all() and (report.adopted28<=report.eligible).all() and (report.retained4<=report.activated).all()
assert (report.withdrawn<=report.registrations).all()
assert (report.active_w1==report.activated).all() and (report.retention_w4==report.retained4).all()
assert (report.first_day_count<=report.eligible).all()
report.to_csv(dest/'cohort_metrics.csv',index=False)
features.to_csv(dest/'feature_adoption.csv',index=False)
audit={'dataset':'OULAD UCI 349','source_url':'https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset','doi':'10.24432/C5KK69','paper_doi':'10.1038/sdata.2017.171','license':'CC BY 4.0','zip_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'registrations':len(s),'unique_learners':int(s.id_student.nunique()),'source_click_rows':total_rows,'eligible_first_12_week_click_rows':scoped_rows,'eligible_first_12_week_clicks':scoped_clicks,'presentations':len(courses),'modules':int(s.code_module.nunique()),'regions':int(s.region.nunique()),'aggregated_groups':len(report),'checks':'unique join keys, reconciled row counts, denominator and subset checks passed'}
out={'audit':audit,'cohorts':report.to_dict('records'),'features':features.to_dict('records')}
(dest/'adoption-data.js').write_text('window.ADOPTION_DATA = '+json.dumps(out,separators=(',',':'))+';\n')
(dest/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(audit,flush=True)
print(report.select_dtypes('number').sum().to_string(),flush=True)
