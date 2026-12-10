import os,json,urllib.request,datetime,math
from pathlib import Path
from xml.sax.saxutils import escape
A=Path('assets'); user=os.environ['PROFILE_USER']; token=os.environ['GH_TOKEN']
q='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q,'variables':{'login':user}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'journal'})
res=json.loads(Path(os.environ['ACTIVITY_FIXTURE']).read_text()) if os.getenv('ACTIVITY_FIXTURE') else json.load(urllib.request.urlopen(req,timeout=45));
if res.get('errors'): raise RuntimeError(res['errors'])
cal=res['data']['user']['contributionsCollection']['contributionCalendar']; weeks=cal['weeks']; days=[d for w in weeks for d in w['contributionDays']]; counts=[d['contributionCount'] for d in days]; run=longest=0
for n in counts: run=run+1 if n else 0; longest=max(run,longest)
current=0
for n in reversed(counts[:-1] if counts and not counts[-1] else counts):
 if not n: break
 current+=1
colors=['#38243e','#60334e','#98618e','#c58eb8','#f1c6e6']; coords=[(x,(datetime.date.fromisoformat(d['date']).weekday()+1)%7,d['contributionCount']) for x,w in enumerate(weeks) for d in w['contributionDays']]
def color(n):return colors[min(4,1+int(math.log2(n))) if n else 0]
def text(x,y,s,size=20):return f'<text x="{x}" y="{y}" fill="#f2e3ed" font-family="Arial,sans-serif" font-size="{size}">{escape(str(s))}</text>'
def save(n,h,b): (A/('edit26-'+n+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}"><rect width="1000" height="{h}" rx="10" fill="#211426"/>{b}</svg>')
def label(x,y,value,size=18,fill="#f2e3ed",bold=False):
 return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{fill}">{escape(str(value))}</text>'
def datefmt(d):
 return datetime.date.fromisoformat(d).strftime("%b %d, %Y")
def span(a,b):
 return datefmt(days[a]['date']) if a==b else datefmt(days[a]['date'])+" – "+datefmt(days[b]['date'])
best_start=best_end=0
r=best=0
for i,n in enumerate(counts):
 r=r+1 if n else 0
 if r>best: best=r; best_start=i-r+1; best_end=i
end=len(days)-1-(1 if counts and not counts[-1] else 0)
b='<defs><linearGradient id="ring"><stop stop-color="#ed83b1"/><stop offset="1" stop-color="#b29aeb"/></linearGradient></defs>'
b+=text(30,30,'A YEAR IN CODE / GITHUB CONTRIBUTIONS',15)
b+='<path d="M333 65V270M667 65V270" stroke="#69445e"/>'
for x,n,title,detail in [(166,cal['totalContributions'],'Total Contributions',span(0,len(days)-1) if days else 'No data'),(500,current,'Current Streak',span(end-current+1,end) if current else 'No active streak'),(834,longest,'Longest Streak',span(best_start,best_end) if best else 'No streak yet')]:
 if x==500:
  b+='<circle cx="500" cy="132" r="64" fill="none" stroke="url(#ring)" stroke-width="7"><animate attributeName="opacity" values="1;.65;1" dur="3s" repeatCount="indefinite"/></circle><circle cx="500" cy="68" r="17" fill="#211426"/><path d="M500 48Q521 67 506 81Q485 88 486 68Q487 61 493 56Q490 71 499 69Q506 65 500 48Z" fill="#f28ab7"/>'
 b+=label(x,149,n,54,bold=True)+label(x,232,title,22,"#f0a2c8" if x==500 else "#e5bed5",True)+label(x,260,detail,14,"#b29acb")
save('activity',295,b)
active=sorted([(x,y,n) for x,y,n in coords if n],key=lambda t:(t[2],t[0],t[1]))
N=len(active)
duration=max(12,N*.45+3)
# Arrive at each square, hold briefly, then move to the next.
arrivals=[(i+.8)/(N+3) for i in range(N)]
index={(x,y):i for i,(x,y,n) in enumerate(active)}
b=text(30,28,'THE COMMIT CAT / collecting contributions',17)
for x,y,n in coords:
 xx=35+x*17; yy=48+y*17
 b+=f'<rect x="{xx}" y="{yy}" width="14" height="14" rx="2" fill="{color(n)}">'
 if n:
  t=arrivals[index[x,y]]
  b+=f'<animate attributeName="fill" values="{color(n)};{colors[0]};{colors[0]}" keyTimes="0;{t:.8f};1" calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/>'
 b+='</rect>'
if active:
 points=[f'{35+x*17} {48+y*17}' for x,y,n in active]
 times=[0]+arrivals+[1]
 vals=[points[0]]+points+[points[-1]]
 b+=f'<g transform="translate({points[0]})"><animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" keyTimes="{";".join(f"{t:.8f}" for t in times)}" dur="{duration}s" calcMode="linear" repeatCount="indefinite"/><path d="M-2 14V-6H3V-1H11V-6H16V14Z" fill="#ffe0f2"/><path d="M16 12h5v-7" fill="none" stroke="#ffe0f2" stroke-width="3"/><path d="M2 5h2m6 0h2" stroke="#211426" stroke-width="2"/><path d="M6 9h2" stroke="#e879a7" stroke-width="2"/></g>'
b+=text(35,194,'COLLECTION PROGRESS / active days',14)
for j,(c,caption) in enumerate(zip(colors[1:],['1 contribution','2–3 contributions','4–7 contributions','8+ contributions'])):
 x=35+j*235
 ids=[i for i,(_,_,n) in enumerate(active) if color(n)==c]
 total=len(ids)
 b+=f'<rect x="{x}" y="209" width="215" height="12" rx="6" fill="{colors[0]}"/>'
 b+=f'<rect x="{x}" y="209" width="0" height="12" rx="6" fill="{c}">'
 if total:
  kt=[0]+[arrivals[i] for i in ids]+[1]
  v=[0]+[215*(i+1)/total for i in range(total)]+[215]
  b+=f'<animate attributeName="width" values="{";".join(f"{a:.4f}" for a in v)}" keyTimes="{";".join(f"{t:.8f}" for t in kt)}" calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/>'
 b+='</rect>'
 b+=text(x,243,caption,13)+text(x,263,f'{total} active days',12)
if not active: b+=text(35,178,'No contributions in this period yet.',13)
save('cat',280,b)
b=text(30,30,'THE CONTRIBUTION LANDSCAPE / isometric activity',17)
for x,y,n in sorted(coords,key=lambda t:t[0]+t[1]):
 xx=85+x*15-y*8; yy=110+x*2+y*11; h=min(85,n*5); b+=f'<path d="M{xx} {yy-h}l8 4v{h}l-8 -4Z" fill="#60334e"/><path d="M{xx+8} {yy-h+4}l8 -4v{h}l-8 4Z" fill="#98618e"/><path d="M{xx} {yy-h}l8 -4 8 4 -8 4Z" fill="{color(n)}"/>'
save('skyline',320,b)
