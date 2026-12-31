import os,json
from playwright.sync_api import sync_playwright as P
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
U='https://owadestig.github.io/not-my-song/'
own=lambda n,k:[f'{n} tune {i} - Band {n} - {1960+i*5}' for i in range(k)]
ALL=['Everyone - Beyoncé - 2003','Everyone (Remastered 2011) - Beyonce - 2011','Everyone - Live at Home - Beyoncé, Guest - 2005']
AB=['Pair Song - Duo - 1990','Pair Song (feat. Someone) - Duo - 1999']
LIST={'Ana':own('Ana',5)+[ALL[0],AB[0],'Wall, Pt. 1 - Pink - 1979','Wall (Part 2) - Pink - 1980'],'Ben':own('Ben',5)+[ALL[1],AB[1]],'Cy':own('Cy',5)+[ALL[2].replace(' - Live',' (Live').replace('Home -','Home) -')]}
H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'};PL={}
def h(r):
  u=r.request.url
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/playlists/' in u:
    k=u.split('/playlists/')[1][0];items=[]
    for i,l in enumerate(PL[k]): # every playlist gives the same song a different ID, as Spotify can
      x=l.rsplit(' - ',2);items.append({'item':{'id':f'{k}{i:021d}','name':x[0],'artists':[{'name':n} for n in x[1].split(', ')],'album':{'release_date':x[2]}}})
    return r.fulfill(headers=H,content_type='application/json',body=json.dumps({'total':len(items),'items':items}))
  if '/me/player/play' in u:return r.fulfill(status=204,headers=H)
  r.abort()
with P() as p:
  g=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_page(viewport={'width':375,'height':740});errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h);g.goto(U);g.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");g.reload()
  S=lambda:json.loads(g.evaluate("localStorage['not-my-song-1']"));c=lambda a:g.click(f'[data-act={a}]')
  def add(n,l):
    k=g.locator('[data-act=edit]').count();g.fill('#name',n)
    PL['abcdef'[len(PL)]]=l;g.fill('#url','https://open.spotify.com/playlist/'+'abcdef'[len(PL)-1]*22);c('add');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={k+1}")
  def game():
    c('begin');g.wait_for_selector('[data-act=play]');s=S();ids=[q['id'] for q in s['players']];name={q['id']:q['name'] for q in s['players']};dealt=[(q['name'],q['tl'][0]) for q in s['players']]
    while S()['screen']!='win':
      s=S();me=s['players'][s['turn']];dealt.append((me['name'],s['cur']));c('play')
      y=s['deck'][s['cur']]['y'];ys=[s['deck'][k]['y'] for k in me['tl']];i=0 if ys[0]<y else len(ys) # wrong on purpose, to use up every song
      g.click(f'[data-act=gap][data-id="{i}"]');c('lock');g.inner_text('.verdict')
      if len(s['deck'][s['cur']]['o'])==len(ids):assert 'From everyone' in g.inner_text('.verdict')
      g.click(':is([data-act=next],[data-act=bank])')
    keys=[k for _,k in dealt];assert len(keys)==len(set(keys)),'a song came up twice'
    for who,k in dealt:
      o=[name[x] for x in s['deck'][k]['o']];assert who not in o or len(o)==len(ids),(who,k,o)
    c('quit');return s['deck'],dict((k,w) for w,k in dealt)
  for n,l in LIST.items():add(n,l)
  g.click('[data-act=target][data-id="5"]');got=set()
  for _ in range(12):
    deck,d=game();e=[k for k in deck if k.startswith('everyone')];q=[k for k in deck if k.startswith('pair')]
    assert len(e)==1 and len(q)==1 and len([k for k in deck if k.startswith('wall')])==2,list(deck);assert deck[e[0]]['y']==2003 and deck[q[0]]['y']==1990
    if q[0] in d:assert d[q[0]]=='Cy'
    if e[0] in d:got.add(d[e[0]])
  print('song everyone has went to',sorted(got));assert got
  while g.locator('[data-act=edit]').count():g.locator('[data-act=edit]').first.click();c('remove')
  add('Ana',own('Same',8));add('Ben',own('Same',8));game();print('two identical playlists still play; errors',errs)
