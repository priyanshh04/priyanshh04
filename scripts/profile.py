"""Refresh the profile using GitHub GraphQL. Python standard library only."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from html import escape
from pathlib import Path
from xml.etree import ElementTree
import subprocess,json,os

USER='priyanshh04'
OUT=Path(__file__).resolve().parents[1]/'assets'/'activity.svg'
def gql(q,**variables):
    payload=json.dumps(dict(query=q,variables={'login':USER,**variables}))
    p=subprocess.run(['gh','api','graphql','--input','-'],input=payload,text=True,capture_output=True,timeout=60)
    if p.returncode:
        raise RuntimeError(p.stderr or 'GitHub GraphQL request failed')
    result=json.loads(p.stdout)
    if result.get('errors') or not result['data']['user']:
        raise ValueError('Incomplete GitHub response')
    return result['data']['user']

def collect(now):
    info=gql('''query($login:String!){user(login:$login){
      followers{totalCount}
      contributionsCollection{
        contributionYears
        contributionCalendar{weeks{contributionDays{date contributionCount}}}
      }
    }}''')
    c=info['contributionsCollection']
    days={d['date']:d['contributionCount'] for w in c['contributionCalendar']['weeks'] for d in w['contributionDays']}
    if len(days)<360: raise ValueError('Incomplete contribution calendar')
    years=set(c['contributionYears']+[now.year])
    fields=[]
    for y in sorted(years):
        end=min(now,datetime(y,12,31,23,59,59,tzinfo=timezone.utc))
        fields.append(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{end:%Y-%m-%dT%H:%M:%SZ}"){{totalCommitContributions}}')
    annual=gql('query($login:String!){user(login:$login){'+' '.join(fields)+'}}')
    commits=sum(a['totalCommitContributions'] for a in annual.values())
    languages=Counter()
    cursor=None
    stars=repos=0
    while True:
        page=gql('''query($login:String!,$after:String){user(login:$login){
          repositories(first:50,after:$after,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false){
            pageInfo{hasNextPage endCursor}
            nodes{name stargazerCount languages(first:25,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}
          }
        }}''',after=cursor)['repositories']
        for r in page['nodes']:
            repos+=1
            stars+=r['stargazerCount']
            if r['name'].lower()!=USER:
                for e in r['languages']['edges']: languages[e['node']['name']]+=e['size']
        if not page['pageInfo']['hasNextPage']: break
        cursor=page['pageInfo']['endCursor']
    if not repos or not languages: raise ValueError('Missing repository data')
    return dict(commits=commits,days=days,stars=stars,repos=repos,followers=info['followers']['totalCount'],languages=dict(languages))

def streak(values):
    best=run=0
    for v in values:
        run=run+1 if v else 0
        best=max(best,run)
    return run,best

def render(data,now,starter=False):
    blue='#55adff'; pale='#a7bdd7'; white='#f0f6ff'
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 675" font-family="DejaVu Sans,Arial,sans-serif"><rect width="1000" height="675" rx="22" fill="#080f1c"/><path d="M28 1H972" stroke="#218aff" stroke-width="3"/>']
    def txt(x,y,t,size=16,col=pale,b=False):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-weight="{700 if b else 400}">{escape(str(t))}</text>')
    def rect(x,y,w,h,col,r=4):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}"/>')
    def line(y):rect(33,y,934,1,'#203149')
    end=now.date()
    days=[end-timedelta(days=i) for i in reversed(range(364))]
    vals=[data['days'].get(str(d),0) for d in days]
    run,best=streak(vals[:-1] if not vals[-1] else vals)
    txt(33,46,'FEATURED REPOSITORIES' if starter else 'GITHUB   /   PUBLIC ACTIVITY',19,blue,True)
    utc=now.replace(tzinfo=timezone.utc) if now.tzinfo is None else now.astimezone(timezone.utc)
    ist=utc.astimezone(timezone(timedelta(hours=5,minutes=30)))
    txt(620,30,utc.strftime('%d %b %Y    %H:%M UTC'),16)
    txt(620,54,ist.strftime('%d %b %Y    %I:%M %p IST'),16,blue)
    metrics=[('Commits found',sum(data['counts'])),('Projects',5),('Active days',sum(v>0 for v in vals)),('Peak day',max(vals))] if starter else [('All-time commits',data['commits']),('Public repos',data['repos']),('Stars received',data['stars']),('Followers',data['followers'])]
    for i,(label,value) in enumerate(metrics):
        x=34+240*i
        txt(x,105,f'{value:,}',40,white,True);txt(x,134,label,17)
    line(157)
    txt(34,193,('Project commits' if starter else 'Contributions')+'   /   52 weeks',20,white,True)
    txt(733,193,f'{sum(vals):,} total',17,blue,True)
    colors=['#152439','#173d70','#185dac','#288bfa','#78ceff']
    peak=max(1,max(vals))
    for i,(d,v) in enumerate(zip(days,vals)):
        x=36+(i//7)*18
        if d.day<=7 and i%7==0 and i<350:txt(x,226,d.strftime('%b'),14)
        rect(x,239+i%7*18,15,15,colors[0 if not v else min(4,1+int(3*(v/peak)**0.5))],3)
    txt(35,397,days[0].strftime('%d %b %Y')+'   —   '+end.strftime('%d %b %Y'),15)
    txt(735,397,'Less',14)
    for i,v in enumerate(colors):rect(780+21*i,384,16,16,v)
    txt(893,397,'More',14)
    line(422)
    if starter:
        txt(35,465,'Default branch commits returned by GitHub',20,white,True)
        for i,(n,v) in enumerate(zip(['MORPH','MDoNER','Exams','Banking NLP','Sentiment'],data['counts'])):
            txt(35+i*190,512,n);txt(35+i*190,549,v,26,blue,True)
        txt(35,594,'First Actions run replaces this project snapshot with account statistics.',17)
    else:
        s.append('<g transform="translate(35 438)"><path fill="#ff732e" d="M12 0C14 9 5 9 6 17Q3 15 3 11C-3 20 3 29 12 29C23 29 28 17 20 9L19 15Q20 6 12 0Z"/><path fill="#ffdc63" d="M12 14C13 20 6 20 8 26Q12 31 17 26Q20 21 12 14Z"/></g>')
        txt(69,463,'Daily streaks',19,white,True)
        for i,(n,v) in enumerate([('Current',run),('Best in 52 weeks',best)]):
            txt(35+i*169,521,v,34,blue,True);txt(35+i*169,551,n,16)
        txt(35,591,'Days with contributions',15)
        txt(425,463,'Languages by code size',19,white,True)
        langs=Counter(data['languages']); total=sum(langs.values())
        from math import tau
        palette=['#54afff','#ff914e','#ffda52','#ff6483','#43e3b1','#b799ff']
        rows=langs.most_common(5)
        rest=total-sum(v for n,v in rows)
        if rest: rows.append(('Other',rest))
        circumference=tau*68
        offset=0
        for i,(n,v) in enumerate(rows):
            color=palette[i]
            length=circumference*v/total
            gap=min(3,length*.15) if len(rows)>1 else 0
            s.append(f'<circle cx="520" cy="563" r="68" fill="none" stroke="{color}" stroke-width="26" transform="rotate(-90 520 563)" stroke-dasharray="{length-gap} {circumference-length+gap}" stroke-dashoffset="{-offset}"><title>{escape(n)} {100*v/total:.1f}%</title></circle>')
            offset+=length
            y=498+i*28
            rect(653,y-12,13,13,color,6)
            txt(679,y,n[:20],16,white)
            txt(895,y,f'{100*v/total:.1f}%',16,color,True)
        txt(488,570,'100%',22,white,True)
    result=''.join(s)+'</svg>'
    ElementTree.fromstring(result)
    return result

def save(data,now):
    previous=OUT.read_text() if OUT.exists() else ''
    import re
    new=render(data,now)
    def stable(v):return re.sub(r'\d\d:\d\d (?:[AP]M )?(UTC|IST)',r'\1',v)
    if stable(previous)==stable(new):return
    temp=OUT.with_suffix('.tmp')
    temp.write_text(new,encoding='utf-8')
    os.replace(temp,OUT)

if __name__=='__main__':
    now=datetime.now(timezone.utc)
    save(collect(now),now)
