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
save('activity',130,text(35,30,'ROLLING YEAR / GITHUB CONTRIBUTIONS',14)+text(35,77,f'{cal["totalContributions"]} contributions',29)+text(370,77,f'{current} day streak',29)+text(690,77,f'{longest} longest',29)+text(35,110,'Updated '+days[-1]['date'],14))
active=[(x,y) for x,y,n in coords if n]; path=active or [(0,0)]; duration=max(12,len(path)*.35); b=text(30,28,'THE COMMIT CAT / collecting contributions',17)
for x,y,n in coords:
 xx=35+x*17; yy=48+y*17; b+=f'<rect x="{xx}" y="{yy}" width="14" height="14" rx="2" fill="{color(n)}">'
 if n:
  t=(path.index((x,y))+.5)/(len(path)+1)
  b+=f'<animate attributeName="fill" values="{color(n)};{colors[0]};{colors[0]}" keyTimes="0;{t:.8f};1" calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/>'
 b+='</rect>'
if active:
 points=';'.join(f'{35+x*17} {48+y*17}' for x,y in path+[path[0]])
 b+=f'<g transform="translate({35+path[0][0]*17} {48+path[0][1]*17})"><animateTransform attributeName="transform" type="translate" values="{points}" dur="{duration}s" calcMode="linear" repeatCount="indefinite"/><path d="M-2 14V-6H3V-1H11V-6H16V14Z" fill="#ffe0f2"/><path d="M16 12h5v-7" fill="none" stroke="#ffe0f2" stroke-width="3"/><path d="M2 5h2m6 0h2" stroke="#211426" stroke-width="2"/><path d="M6 9h2" stroke="#e879a7" stroke-width="2"/></g>'
else: b+=text(35,182,'No contributions in this period yet.',13)
save('cat',185,b)
b=text(30,30,'THE CONTRIBUTION LANDSCAPE / isometric activity',17)
for x,y,n in sorted(coords,key=lambda t:t[0]+t[1]):
 xx=85+x*15-y*8; yy=110+x*2+y*11; h=min(85,n*5); b+=f'<path d="M{xx} {yy-h}l8 4v{h}l-8 -4Z" fill="#60334e"/><path d="M{xx+8} {yy-h+4}l8 -4v{h}l-8 4Z" fill="#98618e"/><path d="M{xx} {yy-h}l8 -4 8 4 -8 4Z" fill="{color(n)}"/>'
save('skyline',320,b)
