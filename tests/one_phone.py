import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
from playwright.sync_api import sync_playwright as P
import json
U='https://owadestig.github.io/not-my-song/';H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
def h(r):
  u=r.request.url
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/play' in u and 'playlists' in u:
    k=u.split('/playlists/')[1][0];return r.fulfill(headers=H,content_type='application/json',body=json.dumps({'total':40,'items':[{'item':{'id':f'{k}{i:021d}','name':f'S{k}{i}','artists':[{'name':k}],'album':{'release_date':str(1960+i)}}} for i in range(40)]}))
  if '/me/player/play' in u:return r.fulfill(status=204,headers=H)
  r.abort()
with P() as p:
  g=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True).new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h);g.goto(U)
  g.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");g.reload()
  S=lambda:json.loads(g.evaluate("localStorage['not-my-song-1']"))
  assert g.locator('[data-act=begin]').count()==0 and 'You need 2 players' in g.inner_text('.bar') and g.locator('.qr,[data-act=invite]').count()==0
  for i,n in enumerate(['Ana','Ben']):
    g.fill('#name',n);g.fill('#url','https://open.spotify.com/playlist/'+'ab'[i]*22);g.tap('[data-act=add]');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={i+1}")
  # the bar steps aside while typing, and is back after adding, closing the keyboard, or a mistake
  shown=lambda:g.evaluate("getComputedStyle(document.querySelector('.bar')).visibility")=='visible'
  assert shown();g.tap('#name');g.wait_for_timeout(50);assert not shown();g.screenshot(path='/tmp/typing.png');g.tap('[data-act=add]');g.wait_for_selector('.err');g.wait_for_timeout(350);assert shown()
  g.tap('#url');g.wait_for_timeout(50);assert not shown();g.evaluate('document.activeElement.blur()');g.wait_for_timeout(350);assert shown();print('typing ok')
  assert 'Start game' in g.inner_text('.bar');g.evaluate('scrollTo(0,400)');g.wait_for_timeout(200);g.screenshot(path='/tmp/one.png');g.evaluate("document.querySelector('.bar').style.position='static'");g.screenshot(path='/tmp/onefull.png',full_page=True)
  g.tap('[data-act=begin]');g.wait_for_selector('[data-act=play]');n=0
  while S()['screen']!='win':
    n+=1;s=S();me=s['players'][s['turn']];y=s['deck'][s['cur']]['y'];g.tap('[data-act=play]');i=sum(s['deck'][k]['y']<=y for k in me['tl']);g.tap(f'[data-act=gap][data-id="{i}"]');g.tap('[data-act=lock]');assert g.inner_text('h2')=='Correct!' and g.locator('.verdict .yr').count()<=3;g.tap(':is([data-act=next],[data-act=bank])')
  g.tap('[data-act=quit]')
  # removing can be undone, and puts the player back in the same place
  names=lambda:[q['name'] for q in S()['players']];g.locator('[data-act=edit]').first.tap();g.tap('[data-act=remove]');assert names()==['Ben'];g.tap('[data-act=undo]');assert names()==['Ana','Ben'];print('undo ok')
  while g.locator('[data-act=edit]').count():g.locator('[data-act=edit]').first.tap();g.tap('[data-act=remove]')
  assert not g.locator('.how:not(#opts) ol').is_visible();g.tap('.how:not(#opts) summary');assert g.locator('.how:not(#opts) ol').is_visible()
  for i,nm in enumerate(['Wilhelmina Montgomery','Mohammed','Wes','Åsa','Maximilian','Zoe']):
    g.fill('#name',nm);g.fill('#url','https://open.spotify.com/playlist/'+'cdefgh'[i]*22);g.tap('[data-act=add]');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={i+1}")
  g.tap('[data-act=begin]');g.wait_for_selector('[data-act=play]')
  for w in (375,320):
    g.set_viewport_size({'width':w,'height':740})
    for i in range(6):
      g.tap('[data-act=play]');boxes=[x.bounding_box() for x in g.locator('.score span').all()];assert len(boxes)==6 and max(b['x']+b['width'] for b in boxes)<=w-10 and max(b['y'] for b in boxes)-min(b['y'] for b in boxes)<8,(w,i,boxes)
      if i==0:g.screenshot(path=f'/tmp/six{w}.png')
      z=lambda:g.evaluate("[document.querySelector('.bar').offsetHeight,document.querySelector('#app').scrollHeight]")
      g.wait_for_timeout(550);b4=z();i==0 and g.screenshot(path='/tmp/bar0.png');g.locator('[data-act=gap]').first.tap();g.wait_for_timeout(300);assert z()==b4,('page jumped',b4,z());i==0 and w==375 and g.screenshot(path='/tmp/bar1.png');w==375 and i==0 and __import__('shutil').copy('/tmp/bar0.png','/tmp/bar00.png');g.tap('[data-act=lock]');g.tap(':is([data-act=next],[data-act=bank])')
  print('six ok')
  print('one phone turns',n,errs)
