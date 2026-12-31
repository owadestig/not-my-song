import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
from playwright.sync_api import sync_playwright as P
from urllib.parse import urlparse,parse_qs
import json,subprocess,time,os,random
random.seed(4)
if os.path.exists('/tmp/relay.log'):os.remove('/tmp/relay.log')
import shutil
shutil.rmtree('/tmp/srv',ignore_errors=True);shutil.copytree(ROOT,'/tmp/srv',ignore=shutil.ignore_patterns('.git','tests'))
_=open('/tmp/srv/index.html').read().replace('wss://broker.emqx.io:8084/mqtt','ws://127.0.0.1:9002').replace('wss://broker.hivemq.com:8884/mqtt','ws://127.0.0.1:9001');open('/tmp/srv/index.html','w').write(_)
W=subprocess.Popen(['python3','-m','http.server','8123','-d','/tmp/srv','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
R=subprocess.Popen(['node','relay.js'],cwd=ROOT+'tests');time.sleep(1.5)
D=ROOT;U='http://127.0.0.1:8123/'
H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'};plays=[];who=[0]
def mk(n):
 def f(rt):
  q=rt.request;u=urlparse(q.url)
  j=lambda o,c=200:rt.fulfill(status=c,headers=H,content_type='application/json',body=json.dumps(o))
  if u.port==8123:
    return rt.continue_()
  if q.method=='OPTIONS':return rt.fulfill(status=200,headers=H)
  if 'spotify' in u.hostname:assert n=='host',n
  if '/playlists/' in u.path:
    k=u.path.split('/')[3][0]
    if k=='x':return j({},404)
    return j({'total':60,'items':[{'item':{'id':f'{k}{i:021d}','name':f'Song {k}{i:02d}','artists':[{'name':'Artist '+k}],'album':{'release_date':str(1955+(i*11+ord(k))%70)}}} for i in range(60)]})
  if u.path.endswith('/play'):plays.append(q.post_data);return rt.fulfill(status=204,headers=H)
  rt.abort()
 return f
L='https://open.spotify.com/playlist/'
try:
 with P() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'));errs=[]
  def phone(n,url):
    g=b.new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True).new_page();g.set_default_timeout(25000);g.on('pageerror',lambda e:errs.append(n+': '+str(e)));g.route('**/*',mk(n));g.goto(url);return g
  h=phone('host',U);h.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");h.reload()
  S=lambda:json.loads(h.evaluate("localStorage['not-my-song-1']"))
  t=time.time();h.tap('[data-act=mode][data-id=many]');h.wait_for_selector('.qr svg');print('room open after',round(time.time()-t,1),'s',S()['room'][0]);link=U+'#'+S()['room']
  h.wait_for_selector('text=Ready for people');h.locator('#ml').scroll_into_view_if_needed();h.evaluate("document.getElementById('ml').scrollIntoView()");h.screenshot(path='/tmp/m1.png')
  G={}
  for n in ['Ben','Cy']:
    g=G[n]=phone(n,link);g.wait_for_selector('#gname')
    if n=='Ben':
      g.fill('#gname','Ben');g.fill('#gurl',L+'x'*22);g.tap('[data-g=join]');g.wait_for_selector('.err');print(g.inner_text('.err'))
    g.fill('#gname',n);g.fill('#gurl',L+n[0].lower()*22);g.tap('[data-g=join]');g.wait_for_selector(f'text=You’re in, {n}')
  # host types while a friend changes details
  h.locator('#name').focus();h.keyboard.type('An');G['Cy'].tap('[data-g=edit]');G['Cy'].fill('#gname','Cyd');G['Cy'].tap('[data-g=join]');G['Cy'].wait_for_selector('text=in, Cyd');G['Cyd']=G.pop('Cy')
  h.wait_for_timeout(200);h.keyboard.type('a');print('host field',h.input_value('#name'))
  h.fill('#url',L+'a'*22);h.tap('[data-act=add]');h.wait_for_function("document.querySelectorAll('[data-act=edit]').length==3")
  cs=[p['c'] for p in S()['players']];print('colours',cs);assert len(set(cs))==3
  G['Cyd'].tap('[data-g=edit]');G['Cyd'].wait_for_function("document.querySelectorAll('.sw button:disabled').length==2");G['Cyd'].screenshot(path='/tmp/m2.png',full_page=True);G['Cyd'].tap('[data-g=color][data-id=brown]');G['Cyd'].tap('[data-g=join]');G['Cyd'].wait_for_selector('text=in, Cyd');assert S()['players'][1]['c']=='brown';h.tap('[data-act=begin]');late=phone('late',link);late.wait_for_selector('text=started without you')
  n=0;shots=0;done=set()
  while S()['screen']!='win' and n<80:
    s=S();me=s['players'][s['turn']];cur=s['deck'][s['cur']];assert me['id'] not in cur['o'];n+=1
    remote=bool(me.get('cid'));g=G[me['name']] if remote else h;a='data-g' if remote else 'data-act'
    if n==4 and remote:g.reload()
    if n==5:h.reload();h.wait_for_timeout(1500)
    if remote and 'skip' not in done:
      done.add('skip');h.tap('[data-act=skip]');assert S()['cur']!=s['cur'];h.tap('[data-act=undo]');assert S()['cur']==s['cur'] and S()['turn']==s['turn'];g.wait_for_selector('[data-g=play]');g.wait_for_timeout(300);print('skip undone')
    k=len(plays);g.tap(f'[{a}=play]');g.wait_for_selector(f'[{a}=gap]');g.wait_for_timeout(250);assert len(plays)==k+1 and cur['u'] in plays[-1]
    assert cur['t'] not in g.inner_text('#app')
    if remote and 'replay' not in done:
      done.add('replay');k=len(plays)
      def rec():
        g.wait_for_timeout(600);m=g.locator('.replay .mini').bounding_box();g.touchscreen.tap(m['x']+m['width']/2,m['y']+m['height']/2)
      rec();g.tap('[data-g=play]');g.wait_for_selector('[data-g=gap]');g.wait_for_timeout(500);assert len(plays)==k+1
      # Spotify drops out on the main phone in the middle of a turn, then comes back
      tok=h.evaluate("localStorage['not-my-song-1-spotify']");h.evaluate("localStorage['not-my-song-1-spotify']='{}'");h.reload();h.wait_for_selector('[data-act=signin]');rec();g.wait_for_selector('text=Connect it again on the main phone')
      h.evaluate("t=>localStorage['not-my-song-1-spotify']=t",tok);h.reload();g.wait_for_selector('[data-g=play]');g.tap('[data-g=play]');g.wait_for_selector('[data-g=gap]');print('friend replay ok')
    ys=[s['deck'][x]['y'] for x in me['tl']];i=sum(y<=cur['y'] for y in ys)
    if random.random()<.3:i=0
    if remote and not shots and len(ys)>=2:
      shots=1;o=G['Cyd' if me['name']=='Ben' else 'Ben'];g.tap(f'[data-g=gap][data-id="{i}"]');g.wait_for_timeout(200);g.screenshot(path='/tmp/m3.png');o.screenshot(path='/tmp/m4.png')
      if n%2:pass
    else:g.tap(f'[{a}=gap][data-id="{i}"]')
    if n==7:g.context.set_offline(True);g.wait_for_timeout(500)
    g.tap(f'[{a}=lock]')
    if n==7:g.wait_for_timeout(1000);g.context.set_offline(False)
    exp=(i==0 or ys[i-1]<=cur['y']) and (i==len(ys) or cur['y']<=ys[i])
    g.wait_for_selector(f':is([{a}=next],[{a}=bank])');assert g.inner_text('h2')==('Correct!' if exp else 'Not quite')
    if exp and 'ok' not in done:done.add('ok');g.wait_for_timeout(900);g.screenshot(path='/tmp/m5.png')
    if not exp and 'no' not in done:done.add('no');g.wait_for_timeout(900);g.screenshot(path='/tmp/m6.png')
    if g.evaluate('scrollY')!=0:raise Exception('scrolled')
    q=S()['n'];g.tap(f':is([{a}=next],[{a}=bank])')
    for _ in range(80):
      if S()['n']!=q or S()['screen']=='win':break
      time.sleep(.1);h.evaluate('1')
    else:raise Exception('stuck '+S()['screen'])
    if remote:g.wait_for_timeout(150)
    for z in [h,*G.values()]:assert z.evaluate('document.documentElement.scrollWidth')<=375
  print('turns',n,'plays',len(plays),S()['screen'],[ (p['name'],len(p['tl'])) for p in S()['players']])
  for z in G.values():z.wait_for_selector('text=winning timeline')
  h.tap('[data-act=begin]');G['Ben'].wait_for_selector('.score');print('round 2 ok');h.tap('[data-act=askquit]');h.tap('[data-act=quit]')
  # steal and the two guesses, across phones
  h.tap('#opts summary');h.tap('[data-id=hard]');h.tap('[data-id=whose]');h.tap('[data-id=song]');h.tap('[data-id=steal]');h.tap('[data-act=begin]');h.wait_for_selector('.score');seen=set()
  for _ in range(60):
    if S()['screen']=='win' or seen>={'extra','stolen','timeout','barred','passed'}:break
    s=S();n=s['n'];me=s['players'][s['turn']];cur=s['deck'][s['cur']];remote=bool(me.get('cid'));g=G[me['name']] if remote else h;a='data-g' if remote else 'data-act'
    fit=lambda q:sum(s['deck'][k]['y']<=cur['y'] for k in q['tl'])
    ys=[s['deck'][k]['y'] for k in me['tl']];good=fit(me);bad=next((i for i in range(len(ys)+1) if not((i==0 or ys[i-1]<=cur['y']) and (i==len(ys) or cur['y']<=ys[i]))),good)
    g.tap(f'[{a}=play]');g.tap(f'[{a}=gap][data-id="{bad}"]');g.tap(f'[{a}=lock]')
    others=[q for q in s['players'] if q is not me];owner=next(q for q in others if q['id'] in cur['o']);free=[q for q in others if q['id'] not in cur['o']]
    g.wait_for_selector(f'[{a}=who]');assert g.locator(f'[{a}=who]').count()==2 and cur['t'] not in g.inner_text('#app')
    for z in G.values():assert cur['t'] not in z.evaluate("document.documentElement.outerHTML")
    g.fill('#gt',cur['t'].lower());g.fill('#ga','the '+cur['a']);g.tap(f'[{a}=who][data-id="{owner["id"]}"]');assert g.input_value('#gt')==cur['t'].lower();g.tap(f'[{a}=answer]');seen.add('extra');h.wait_for_function("JSON.parse(localStorage['not-my-song-1']).screen!='extra'")
    if S()['screen']=='steal':
      canr=[q for q in free if q.get('cid') and S()['steals'][q['id']]>0]
      ow=G.get(owner['name']) if owner.get('cid') and S()['steals'][owner['id']]>0 else None
      if ow and 'barred' not in seen:ow.tap('[data-g=steal]');ow.wait_for_selector('text=own playlist, so you can');seen.add('barred');assert S()['steals'][owner['id']]>0;ow=None
      if canr and 'stolen' not in seen:
        q=canr[0];z=G[q['name']];before=S()['steals'][q['id']];z.tap('[data-g=steal]');z.wait_for_selector('text=steal it!');z.screenshot(path='/tmp/s1.png');z.tap(f'[data-g=gap][data-id="{fit(q)}"]');z.tap('[data-g=lock]');h.wait_for_selector('.verdict')
        assert S()['steals'][q['id']]==before-1;st=S();assert st['thief']==q['id'];z.wait_for_selector('.verdict')
        if bad!=good or not((bad==0 or ys[bad-1]<=cur['y']) and (bad==len(ys) or cur['y']<=ys[bad])):assert 'Stolen!' in z.inner_text('h2') and 'stole it' in h.inner_text('h2');seen.add('stolen');z.wait_for_timeout(900);z.screenshot(path='/tmp/s2.png');won=(q['name'],len(q['tl'])+1)
      elif 'timeout' not in seen and 'stolen' in seen:
        z=next(iter(G.values()));z.screenshot(path='/tmp/s3.png');t0=time.time();h.wait_for_selector('.verdict',timeout=16000);assert time.time()-t0>5;seen.add('timeout')
      elif canr:
        for q in [x for x in others if x.get('cid')]:
          z=G[q['name']]
          if q['id'] in {x['id'] for x in S()['players'] if S()['steals'][x['id']]>0} and q['id'] not in S()['passed']:z.wait_for_selector('[data-g=pass]');z.tap('[data-g=pass]')
        if all(x.get('cid') for x in others):h.wait_for_selector('.verdict',timeout=5000);seen.add('passed')
    if S()['screen']=='steal':h.tap('[data-act=finish]')
    h.wait_for_selector(':is([data-act=next],[data-act=bank])');h.tap(':is([data-act=next],[data-act=bank])');h.wait_for_function('n=>{const s=JSON.parse(localStorage["not-my-song-1"]);return s.n!==n||s.screen==="win"}',arg=n);[z.wait_for_timeout(200) for z in G.values()]
    if 'stolen' in seen and 'won' in dir() and won:assert next(len(q['tl']) for q in S()['players'] if q['name']==won[0])==won[1];won=None
  print('steal across phones',sorted(seen));assert seen>={'extra','stolen','timeout','barred'}
  if S()['screen']!='win':h.tap('[data-act=askquit]')
  h.tap('[data-act=quit]')
  # house rules and a streak, played from a friend's phone
  if not h.locator('[data-id=house]').is_visible():h.tap('#opts summary')
  h.tap('[data-id=house]');h.tap('[data-act=begin]');h.wait_for_selector('.score')
  for _ in range(12):
    s=S();me=s['players'][s['turn']];cur=s['deck'][s['cur']]
    if me.get('cid'):break
    h.tap('[data-act=skip]') if h.locator('[data-act=skip]').count() else (h.tap('[data-act=play]'),h.locator('[data-act=gap]').first.tap(),h.tap('[data-act=lock]'),h.tap('[data-act=answer]'),h.locator('[data-act=finish]').tap() if S()['screen']=='steal' else None,h.wait_for_selector('.verdict'),h.tap(':is([data-act=next],[data-act=bank])'))
  g=G[me['name']];start=len(me['tl']);ident=me['id']
  def turn(title,artist,wrong=False):
    s=S();me=next(q for q in s['players'] if q['id']==ident);cur=s['deck'][s['cur']];ys=[s['deck'][k]['y'] for k in me['tl']];i=sum(y<=cur['y'] for y in ys)
    if wrong:i=next(j for j in range(len(ys)+1) if not((j==0 or ys[j-1]<=cur['y']) and (j==len(ys) or cur['y']<=ys[j])))
    g.tap('[data-g=play]');g.tap(f'[data-g=gap][data-id="{i}"]');g.tap('[data-g=lock]');g.wait_for_selector('#gt');g.fill('#gt',cur['t'] if title else 'no idea');g.fill('#ga',cur['a'] if artist else 'nobody');g.locator('#ga').press('Enter');g.wait_for_timeout(350);g.tap('[data-g=answer]');h.wait_for_function("JSON.parse(localStorage['not-my-song-1']).screen!='extra'")
    if S()['screen']=='steal':h.tap('[data-act=finish]')
    g.wait_for_selector('.verdict');g.wait_for_timeout(200)
  size=lambda:next(len(q['tl']) for q in S()['players'] if q['id']==ident)
  turn(True,False);assert 'Correct!' in g.inner_text('h2') and '1 card unbanked' in g.inner_text('.verdict');g.tap('[data-g=more]');g.wait_for_selector('text=1 card at risk');assert g.locator('.c.loose').count()==1 and f'{start}+1' in g.inner_text('.score') and f'{start}+1' in h.inner_text('.score')
  turn(False,True);assert '2 cards unbanked' in g.inner_text('.verdict');g.wait_for_timeout(700);g.screenshot(path='/tmp/k1.png');g.tap('[data-g=more]');g.wait_for_selector('text=2 cards at risk');g.screenshot(path='/tmp/k2.png');assert size()==start+2
  turn(False,False);assert 'All 2 unbanked cards are lost' in g.inner_text('.verdict');g.tap('[data-g=next]');h.wait_for_function("n=>JSON.parse(localStorage['not-my-song-1']).loose.length==0");assert size()==start;print('streak from a friend\'s phone ok')
  h.tap('[data-act=askquit]');h.tap('[data-act=quit]')
  late.wait_for_selector('#gname')
  for i in range(3):
    h.fill('#name',f'P{i}');h.fill('#url',L+'def'[i]*22);h.tap('[data-act=add]');h.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={4+i}")
  assert h.locator('#name').count()==0 and len({p['c'] for p in S()['players']})==6;late.wait_for_selector('text=This game is full');print('cap ok')
  h.tap('[data-act=mode][data-id=one]');assert 'Remove the players' in h.inner_text('.err') and S()['room']
  while h.locator('[data-act=edit]').count():h.locator('[data-act=edit]').first.tap();h.tap('[data-act=remove]')
  h.tap('[data-act=mode][data-id=one]');assert not S()['room'] and h.locator('.qr').count()==0;G['Ben'].wait_for_selector('text=a wrap');print('closed ok; errors',errs)
  l=open('/tmp/relay.log').read();print('plaintext leak:',any(w in l for w in ['Ben','Song','spotify']),l.count('\n'))
finally:R.terminate();W.terminate()
from PIL import Image
f=[Image.open(f'/tmp/m{i}.png').convert('RGB') for i in range(1,7)];o=Image.new('RGB',(375*6,1100),'white')
for i,x in enumerate(f):o.paste(x,(375*i,0))
o.save('/tmp/m.png')
