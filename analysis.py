from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
raw = pd.read_csv(ROOT / 'job-board-applications.csv')
df = raw.drop_duplicates().copy()
assert df.application_id.is_unique
print('Rows:', len(raw), '->', len(df))
mode = df.work_mode.str.strip().str.lower().str.replace('-', '_', regex=False)
print('Work-mode labels corrected:', (mode != df.work_mode).sum())
df['work_mode'] = mode
print('Missing sources:', df.source.isna().sum())
df['source'] = df.source.fillna('unknown')
df['applied_on'] = pd.to_datetime(df.applied_on, format='%Y-%m-%d')
assert df.applied_on.between('2026-07-01', '2026-09-30').all()
assert df.steps_done.between(0, 4).all()
assert df.stipend_inr_month.ge(0).all()
assert df.days_to_first_reply.dropna().ge(0).all()
assert df.work_mode.isin(['remote','hybrid','on_site']).all()
for col in ['shortlisted','interviewed','hired']:
    assert df[col].isin(['yes','no']).all()
assert not ((df.hired == 'yes') & (df.interviewed == 'no')).any()
assert not ((df.interviewed == 'yes') & (df.shortlisted == 'no')).any()
df['hire'] = df.hired.eq('yes')
df['shortlist'] = df.shortlisted.eq('yes')
df['completion'] = df.steps_done.eq(4).map({True:'All 4 steps', False:'0–3 steps'})
df['pay'] = df.stipend_inr_month.gt(0).map({True:'Paid',False:'Unpaid'})

def rates(groups, outcome):
    result = df.groupby(groups)[outcome].agg(applications='size', successes='sum')
    result['per_100'] = 100 * result.successes / result.applications
    return result

source = rates('source','hire').sort_values('per_100',ascending=False)
role = rates(['role_category','source'],'hire')
steps = rates('completion','shortlist')
reply = df.groupby('pay').days_to_first_reply.agg(applications='size', replies='count', mean_days='mean', median_days='median')
reply['no_reply'] = reply.applications - reply.replies
reply['no_reply_pct'] = 100 * reply.no_reply / reply.applications
for name, table in [('source_rates',source),('role_source_rates',role),('shortlist_rates',steps),('reply_rates',reply)]:
    print('\n'+name+'\n'+table.round(2).to_string())
    table.to_csv(ROOT / (name+'.csv'),float_format='%.6f')
print('\nShortlist gap (percentage points):', steps.loc['All 4 steps','per_100']-steps.loc['0–3 steps','per_100'])
print('No-reply gap (percentage points):',reply.loc['Unpaid','no_reply_pct']-reply.loc['Paid','no_reply_pct'])
# One chart: compare shortlist rates with denominators visible.
fig, ax = plt.subplots(figsize=(7.5,4.2))
labels = ['All 4 steps','0–3 steps']
values = steps.loc[labels,'per_100']
bars = ax.barh(labels, values, color=['#287c78','#a9b6c0'],height=.48)
ax.invert_yaxis(); ax.set_xlim(0,65)
for bar, label in zip(bars,labels):
    r=steps.loc[label]
    ax.text(bar.get_width()+1,bar.get_y()+bar.get_height()/2,f'{r.per_100:.1f}%  ({int(r.successes)}/{int(r.applications)})',va='center',fontsize=11)
ax.set_xlabel('Applications shortlisted (%)')
ax.set_title('Shortlisting is more common after all four steps',loc='left',fontweight='bold',pad=16)
ax.spines[['top','right','left']].set_visible(False)
ax.tick_params(axis='y',length=0); ax.set_axisbelow(True); ax.grid(axis='x',alpha=.18)
fig.text(.12,.02,'July–September 2026 | 1,200 unique applications | Association, not causation',fontsize=9,color='#555555')
fig.tight_layout(rect=[0,.07,1,1]); fig.savefig(ROOT/'shortlist_chart.png',dpi=180,bbox_inches='tight'); plt.close(fig)
