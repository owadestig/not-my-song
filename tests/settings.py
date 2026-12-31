"""Game settings around one phone: spread-out years, steal, the three rule sets, and streaks."""
import os,json,collections
NEXT=':is([data-act=next],[data-act=bank])'
from playwright.sync_api import sync_playwright as P
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
U='https://owadestig.github.io/not-my-song/';H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
YEAR={'a':lambda i:2022+i%3,'b':lambda i:1960+i,'c':lambda i:1961+i} # Ana only has songs from 2022 to 2024
def h(r):
  u=r.request.url
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/playlists/' in u:
    k=u.split('/playlists/')[1][0];return r.fulfill(headers=H,content_type='application/json',body=json.dumps({'total':50,'items':[{'item':{'id':f'{k}{i:021d}','name':f'Tune {k}{i:02d}','artists':[{'name':k}],'album':{'release_date':str(YEAR[k](i))}}} for i in range(50)]}))
  if '/me/player/play' in u:return r.fulfill(status=204,headers=H)
  r.abort()
with P() as p:
  g=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True).new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h);g.goto(U)
  g.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");g.reload()
  S=lambda:json.loads(g.evaluate("localStorage['not-my-song-1']"));t=lambda q:g.tap(q);act=lambda a,i=None:t(f'[data-act={a}]'+(f'[data-id="{i}"]' if i is not None else ''))
  for i,n in enumerate(['Ben','Cy','Ana']):
    g.fill('#name',n);g.fill('#url','https://open.spotify.com/playlist/'+'bca'[i]*22);act('add');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={i+1}")
  def share(rounds): # how often a turn gets one of Ana's 2022 to 2024 songs, when it could
    hit=tot=0
    for _ in range(rounds):
      act('begin');g.wait_for_selector('[data-act=swap]')
      for _ in range(12):
        s=S();me=s['players'][s['turn']]
        if me['name']!='Ana':tot+=1;hit+=s['deck'][s['cur']]['y']>=2022
        act('swap')
      act('askquit');act('quit')
    return hit/max(tot,1)
  assert not g.locator('[role=switch]').first.is_visible();t('#opts summary');g.screenshot(path='/tmp/o1.png');opt=S()['opt'];assert opt['rules']=='easy' and opt['spread'] and not opt['steal']
  act('target',10);wide=share(12);act('opt','spread') if g.locator('[role=switch]').first.is_visible() else (t('#opts summary'),act('opt','spread'));flat=share(12);print(f'recent songs: {flat:.0%} without spreading, {wide:.0%} with');assert wide<flat*.7
  def panel():
    if not g.locator('[role=switch]').first.is_visible():t('#opts summary')
  def start(rules,**o):
    panel();act('rules',rules);cur=S()['opt']
    for k,v in o.items(): # tick before unticking, because hard mode keeps at least one
      if v and not S()['opt'][k]:act('opt',k)
    for k,v in o.items():
      if not v and S()['opt'][k]:act('opt',k)
    act('begin');g.wait_for_selector('[data-act=play]')
  def stop():
    if S()['screen']!='win':act('askquit')
    act('quit')
  def info():
    s=S();me=s['players'][s['turn']];c=s['deck'][s['cur']];yy=lambda q:[s['deck'][k]['y'] for k in q['tl']];ok=lambda q,i:(i==0 or yy(q)[i-1]<=c['y']) and (i==len(q['tl']) or c['y']<=yy(q)[i])
    spots=lambda q,want:next((i for i in range(len(q['tl'])+1) if ok(q,i)==want),None)
    others=[q for q in s['players'] if q is not me];owner=next(q for q in others if q['id'] in c['o']);return s,me,c,spots,owner,next((q for q in others if q is not owner),None)
  player=lambda q:next(x for x in S()['players'] if x['id']==q['id'])
  def setyear(y):g.evaluate("y=>{const e=document.getElementById('exact');e.value=y;e.dispatchEvent(new Event('input',{bubbles:true}))}",y)
  # the panel: three rule sets, and the ticks only show in hard mode
  panel();assert g.locator('[role=radio]').count()==3 and g.locator('[role=checkbox]').count()==0;act('rules','hard');assert g.locator('[role=checkbox]').count()==3;act('opt','exact');assert S()['opt']['exact'];g.locator('#opts').scroll_into_view_if_needed();g.evaluate("document.querySelector('#opts').scrollIntoView()");g.screenshot(path='/tmp/o2.png');act('opt','steal');act('opt','steal');print('panel ok')
  # easy, with steal
  start('easy',steal=True);assert set(S()['steals'].values())=={2};seen=collections.Counter()
  for _ in range(40):
    if S()['screen']=='win' or all(seen[k] for k in ('stolen','failed','barred')):break
    s,me,c,spots,owner,thief=info();good,bad=spots(me,True),spots(me,False);want='stolen' if not seen['stolen'] else 'failed' if not seen['failed'] else 'barred'
    if bad is None and want!='failed':want='skip'
    act('play');act('gap',good if want in('failed','skip') else bad);act('lock');before=S()['steals'];assert S()['screen']=='steal' and c['t'] not in g.inner_text('#app')
    if want=='barred' and before[owner['id']]:act('steal',owner['id']);assert 'own playlist' in g.inner_text('.err') and S()['steals']==before
    if want in('stolen','failed') and before[thief['id']]:act('steal',thief['id']);act('gap',spots(thief,True));act('lock')
    else:act('finish')
    g.wait_for_selector('.verdict')
    if want=='stolen':assert 'stole it' in g.inner_text('h2') and S()['steals'][thief['id']]==before[thief['id']]-1
    if want=='failed':assert 'Correct!' in g.inner_text('h2') and 'tried to steal' in g.inner_text('#app')
    t(NEXT);assert len(player(me)['tl'])==len(me['tl'])+(want in('failed','skip')) and len(player(thief)['tl'])==len(thief['tl'])+(want=='stolen');seen[want]+=1
  assert all(seen[k] for k in ('stolen','failed','barred')),seen;stop();print('steal ok')
  # house rules: one play is (spot, title, artist, year)
  def play(spot=True,title=True,artist=True,year=False,ti=None):
    s,me,c,spots,owner,thief=info();act('play');act('gap',spots(me,spot));act('lock');t1,a1=ti or c['t'],c['a'];g.fill('#gt',t1 if title else 'no idea');g.fill('#ga',a1 if artist else 'nobody')
    lo,hi=int(g.get_attribute('#exact','min')),int(g.get_attribute('#exact','max'));setyear(c['y'] if year else lo if c['y']!=lo else hi);g.evaluate('document.activeElement.blur()');g.wait_for_timeout(300);act('answer')
    if S()['screen']=='steal':act('finish')
    g.wait_for_selector('.verdict');return me,g.inner_text('.verdict'),lo==hi
  start('house');assert S()['opt']['steal'];me,txt,_=play(title=False);n=len(me['tl']);assert 'Correct!' in txt and '1 card unbanked' in txt
  act('more');assert S()['turn']==next(i for i,q in enumerate(S()['players']) if q['id']==me['id']) and len(player(me)['tl'])==n+1 and f'{n}+1/' in g.inner_text('.score') and '1 card at risk' in g.inner_text('#app')
  g.tap('[data-act=play]');assert g.locator('.c.loose').count()==1 and g.locator('[data-act=gap]').count()==n+2;g.wait_for_timeout(600);g.screenshot(path='/tmp/k3.png');g.locator('.replay .mini').dispatch_event('click') # the unbanked card is part of the timeline
  st=S()['steals'][me['id']];me2,txt,_=play(year=True);assert 'Perfect!' in txt and 'this card is safe' in txt and 'Earned a steal' in g.inner_text('#app');g.wait_for_timeout(700);g.screenshot(path='/tmp/k4.png');act('more');assert S()['steals'][me['id']]==st+1 and len(S()['loose'])==1
  _,txt,_=play(artist=False);assert '2 cards unbanked' in txt;act('more');_,txt,_=play(title=False,artist=False);assert 'the title or the artist had to be right' in txt and 'All 2 unbanked cards are lost' in txt and g.locator('[data-act=count]').count()==2;g.wait_for_timeout(700);g.screenshot(path='/tmp/k5.png')
  act('count','a');assert 'Correct!' in g.inner_text('h2');act('count','a');act('next');assert len(player(me)['tl'])==n+1 and S()['turn']!=next(i for i,q in enumerate(S()['players']) if q['id']==me['id']) # only the perfect card stayed
  me,txt,_=play();act('more');play();act('bank');assert len(player(me)['tl'])==len(me['tl'])+2 and not S()['loose'];print('house rules and streaks ok');stop()
  # a streak can win the game at once, and skipping someone banks what they had
  act('target',5);start('easy',steal=False)
  for i in range(4):
    s,me,c,spots,_,_=info();act('play');act('gap',spots(me,True));act('lock');g.wait_for_selector('.verdict')
    if i<3:act('more')
  assert g.locator('[data-act=more]').count()==0 and 'See who won' in g.inner_text('.bar') and 'That makes 5 of 5' in g.inner_text('.verdict');act('bank');assert S()['screen']=='win' and f"{me['name']} wins" in g.inner_text('h1');stop();print('winning streak ok')
  # hard mode: everything ticked has to be right, and nothing earns steals
  act('target',10)
  start('hard',exact=True,song=True,whose=True,steal=True)
  for miss in (None,'year','title','owner'):
    s,me,c,spots,owner,thief=info();act('play');act('gap',spots(me,True));act('lock');g.fill('#gt','zzz' if miss=='title' else c['t']);g.fill('#ga',c['a']);g.evaluate('document.activeElement.blur()');g.wait_for_timeout(300)
    lo,hi=int(g.get_attribute('#exact','min')),int(g.get_attribute('#exact','max'));setyear(c['y'] if miss!='year' else lo if c['y']!=lo else hi)
    if miss=='year' and lo==hi:miss=None
    act('who',(thief if miss=='owner' else owner)['id']);act('answer');act('finish');g.wait_for_selector('.verdict');txt=g.inner_text('.verdict')
    assert ('Correct!' in txt) if not miss else (f'the {miss} had to be right too' in txt),(miss,txt)
    assert 'Earned' not in g.inner_text('#app');t(NEXT);assert len(player(me)['tl'])==len(me['tl'])+(not miss) and set(S()['steals'].values())=={2}
  stop();print('hard mode ok')
  # two players: no names and no stealing, the rest still works
  g.locator('[data-act=edit]').last.tap();act('remove');panel();assert 'with 3 players or more' in g.inner_text('#opts');act('begin');g.wait_for_selector('[data-act=play]');act('play');g.locator('[data-act=gap]').first.tap();act('lock');assert g.locator('[data-act=who]').count()==0 and g.locator('#gt').count()==1;act('answer');g.wait_for_selector('.verdict')
  print('two players ok; errors',errs)
