"""Game settings around one phone: spread-out years, steal, the two guesses, and what each one earns."""
import os,json,collections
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
  assert not g.locator('[role=switch]').first.is_visible();t('#opts summary');g.screenshot(path='/tmp/o1.png');opt=S()['opt'];assert opt=={'spread':True,'steal':False,'exact':False,'whose':False,'song':False}
  act('target',10);wide=share(12);act('opt','spread') if g.locator('[role=switch]').first.is_visible() else (t('#opts summary'),act('opt','spread'));flat=share(12);print(f'recent songs: {flat:.0%} without spreading, {wide:.0%} with');assert wide<flat*.7
  if not g.locator('[role=switch]').first.is_visible():t('#opts summary')
  act('opt','exact');act('opt','whose');assert 'Hard mode' in g.inner_text('#opts');act('opt','steal');assert 'Hard mode' not in g.inner_text('#opts');g.locator('#opts').scroll_into_view_if_needed();g.screenshot(path='/tmp/o2.png')
  act('begin');g.wait_for_selector('[data-act=play]');assert set(S()['steals'].values())=={2};seen=collections.Counter()
  while S()['screen']!='win' and (seen.total()<9 or not all(seen[k] for k in ('both','stolen','failed','wrongspot','barred'))):
    s=S();me=s['players'][s['turn']];c=s['deck'][s['cur']];y=c['y'];ys=[s['deck'][k]['y'] for k in me['tl']];ok=lambda q,i:(i==0 or s['deck'][q['tl'][i-1]]['y']<=y) and (i==len(q['tl']) or y<=s['deck'][q['tl'][i]]['y'])
    good=next(i for i in range(len(ys)+1) if ok(me,i));bad=next((i for i in range(len(ys)+1) if not ok(me,i)),None)
    others=[q for q in s['players'] if q is not me];owner=next(q for q in others if q['id'] in c['o']);thief=next(q for q in others if q is not owner)
    want='both' if not seen['both'] else 'stolen' if not seen['stolen'] else 'failed' if not seen['failed'] else 'wrongspot' if not seen['wrongspot'] else 'barred'
    if want!='both' and want!='failed' and bad is None:want='both'
    act('play');act('gap',good if want in('both','failed') else bad);act('lock');assert c['t'] not in g.inner_text('#app') and 'Tap a name' in g.inner_text('.bar')
    d=y-int(g.input_value('#exact'))
    if want=='both':
      for _ in range(abs(d)) if abs(d)<4 else []:act('step',1 if d>0 else -1)
      if abs(d)>=4:g.evaluate("y=>{const e=document.getElementById('exact');e.value=y;e.dispatchEvent(new Event('input',{bubbles:true}))}",y)
      assert g.inner_text('#exactn')==str(y)
    act('who',owner['id']);seen[want]==0 and want=='both' and g.screenshot(path='/tmp/o3.png');act('answer');before=S()['steals']
    if S()['screen']=='steal':
      if want=='barred' and before[owner['id']]:act('steal',owner['id']);assert 'own playlist' in g.inner_text('.err') and S()['steals']==before
      if want in('stolen','failed') and before[thief['id']]:
        want=='stolen' and g.screenshot(path='/tmp/o4.png');act('steal',thief['id']);i=next(i for i in range(len(thief['tl'])+1) if ok(thief,i));act('gap',i);act('lock')
      else:act('finish')
    g.wait_for_selector('.verdict');now=S()['steals'];txt=g.inner_text('#app')
    if want=='both':assert 'Correct!' in txt and 'Earned 2 steals' in txt
    if want=='stolen':assert 'stole it' in txt and now[thief['id']]==before[thief['id']]-1;g.wait_for_timeout(900);g.screenshot(path='/tmp/o5.png')
    if want=='failed':assert 'Correct!' in txt and 'tried to steal' in txt and 'Earned' in txt
    if want in('wrongspot','barred'):assert 'spotted' in txt and 'Earned' not in txt
    act('next');e=S();size=lambda st,q:next(len(x['tl']) for x in st['players'] if x['id']==q['id'])
    assert size(e,me)==len(me['tl'])+(want in('both','failed')) and size(e,thief)==len(thief['tl'])+(want=='stolen')
    if want=='both':assert e['steals'][me['id']]==before[me['id']]+2
    if want in('wrongspot','barred'):assert e['steals'][me['id']]==before[me['id']]
    seen[want]+=1;assert g.evaluate('document.documentElement.scrollWidth')<=375
  print('rules',dict(seen));assert all(seen[k] for k in ('both','stolen','failed','wrongspot','barred'))
  # with two players there is nothing to steal, so the game goes straight to the answer
  if S()['screen']!='win':act('askquit')
  act('quit')
  # hard mode: without Steal, the guesses have to be right to keep the card
  def hard(names,rounds):
    act('begin');g.wait_for_selector('[data-act=play]')
    for right_year,right_name in rounds:
      s=S();me=s['players'][s['turn']];c=s['deck'][s['cur']];i=sum(s['deck'][k]['y']<=c['y'] for k in me['tl']);act('play');act('gap',i);act('lock');assert 'only keep the card' in g.inner_text('#app') and g.locator('[data-act=who]').count()==(2 if names else 0)
      g.evaluate("y=>{const e=document.getElementById('exact');e.value=y;e.dispatchEvent(new Event('input',{bubbles:true}))}",c['y'])
      lo,hi=int(g.get_attribute('#exact','min')),int(g.get_attribute('#exact','max'))
      if not right_year:
        if lo==hi:right_year=True
        else:act('step',1 if c['y']<hi else -1)
      if names:
        o=[q for q in s['players'] if q is not me];act('who',next(q['id'] for q in o if (q['id'] in c['o'])==right_name))
      act('answer');g.wait_for_selector('.verdict');win=right_year and right_name;txt=g.inner_text('.verdict');assert ('Correct!' in txt)==win and ('Right spot, but the' in txt)==(not win),txt;assert g.locator('[data-act=steal]').count()==0 and 'Earned' not in g.inner_text('#app')
      if not win:g.wait_for_timeout(700);g.screenshot(path='/tmp/h1.png')
      act('next');assert next(len(q['tl']) for q in S()['players'] if q['id']==me['id'])==len(me['tl'])+win
    act('askquit');act('quit')
  if not g.locator('[role=switch]').first.is_visible():t('#opts summary')
  act('opt','steal');hard(True,[(True,True),(True,False),(False,True),(False,False)]);print('hard mode ok')
  g.locator('[data-act=edit]').last.tap();act('remove');hard(False,[(True,True),(False,True)]) # two players: only the year is asked
  print('two players ok')
  # title and artist, typed: small mistakes are fine, and the table can overrule the rest
  if not g.locator('[role=switch]').first.is_visible():t('#opts summary')
  act('opt','exact');act('opt','song');act('begin');g.wait_for_selector('[data-act=play]')
  def song(ti,ar,place=True):
    s=S();me=s['players'][s['turn']];c=s['deck'][s['cur']];ys=[s['deck'][k]['y'] for k in me['tl']];i=sum(y<=c['y'] for y in ys)
    if not place:i=next(j for j in range(len(ys)+1) if not((j==0 or ys[j-1]<=c['y']) and (j==len(ys) or c['y']<=ys[j])))
    act('play');act('gap',i);act('lock');g.fill('#gt',ti(c));g.fill('#ga',ar(c));g.wait_for_timeout(50);assert g.evaluate("getComputedStyle(document.querySelector('.bar')).visibility")=='hidden';g.screenshot(path='/tmp/n1.png')
    g.locator('#ga').press('Enter');g.wait_for_timeout(350);act('answer');g.wait_for_selector('.verdict');return me,c
  size=lambda me:next(len(q['tl']) for q in S()['players'] if q['id']==me['id'])
  me,c=song(lambda c:c['t'].lower().replace('tune','tnue'),lambda c:c['a'].upper());assert 'Correct!' in g.inner_text('h2') and not g.locator('[data-act=count]').count();act('next');assert size(me)==len(me['tl'])+1
  me,c=song(lambda c:'something else',lambda c:'<b>x</b>');assert 'the title and the artist had to be right' in g.inner_text('.verdict') and g.locator('[data-act=count]').count()==2 and not g.locator('.notes b').count();g.wait_for_timeout(600);g.screenshot(path='/tmp/n2.png')
  act('count','t');assert 'Not quite' in g.inner_text('h2');act('count','a');assert 'Correct!' in g.inner_text('h2');act('count','a');assert 'Not quite' in g.inner_text('h2');act('count','a');act('next');assert size(me)==len(me['tl'])+1
  me,c=song(lambda c:'',lambda c:c['a']);assert 'the title had to be right' in g.inner_text('.verdict') and 'No title' in g.inner_text('#app') and not g.locator('[data-act=count]').count();act('next');assert size(me)==len(me['tl'])
  me,c=song(lambda c:c['t'],lambda c:c['a'],False);assert 'It goes' in g.inner_text('.verdict');act('next');assert size(me)==len(me['tl'])
  print('title and artist ok; errors',errs)
