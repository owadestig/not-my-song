"""Connecting Spotify (required), playing songs, a sleeping or silent Spotify, and the way back to the record."""
import os,json
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright as P
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
U='https://owadestig.github.io/not-my-song/';H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
plays=[];scopes=[];mode=['ok']
def h(r):
  u=r.request.url;J=lambda o,c=200:r.fulfill(status=c,headers=H,content_type='application/json',body=json.dumps(o))
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if '/authorize' in u:
    a=parse_qs(urlparse(u).query);scopes.append(a['scope'][0]);return r.fulfill(status=302,headers={'Location':a['redirect_uri'][0]+('?error=access_denied' if mode[0]=='deny' else '?code=c&state='+a['state'][0])})
  if '/api/token' in u:return J({},400) if mode[0]=='revoked' else J({'access_token':'t','refresh_token':'r','expires_in':3600})
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/devices' in u:return J({'devices':[] if mode[0]=='asleep' else [{'id':'d1','type':'Smartphone','is_restricted':False}]})
  if '/playlists/' in u:
    k=u.split('/playlists/')[1][0];return J({'total':40,'items':[{'item':{'id':f'{k}{i:021d}','name':f'Tune {k}{i:02d}','artists':[{'name':k}],'album':{'release_date':str(1960+i)}}} for i in range(40)]})
  if '/me/player/play' in u:
    if mode[0]=='silent':return
    plays.append(u);return r.fulfill(status=404 if mode[0]=='asleep' else 204,headers=H)
  r.abort()
with P() as p:
  g=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True).new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h)
  S=lambda:json.loads(g.evaluate("localStorage['not-my-song-1']"));token=lambda j:g.evaluate("j=>localStorage['not-my-song-1-spotify']=JSON.stringify(j)",j)
  # an old save with songs that have no Spotify ID, and the old in-page setting
  g.goto(U);token({'web':True});g.evaluate("localStorage['not-my-song-1']=JSON.stringify({screen:'dj',turn:0,cur:'x|y',deck:{'x|y':{t:'x',a:'y',y:1990,o:['1']}},players:[{id:'1',name:'Old',songs:[{t:'x',a:'y',y:1990,u:''}],tl:['x|y']}]})");g.reload()
  assert g.inner_text('.bar').strip()=='Connect Spotify' and g.locator('#name,[data-act=begin],[data-act=mode]').count()==0;g.screenshot(path='/tmp/gate.png')
  mode[0]='deny';g.tap('[data-act=signin]');g.wait_for_selector('.err');assert g.locator('#name').count()==0
  mode[0]='ok';g.tap('[data-act=signin]');g.wait_for_selector('#name');assert 'streaming' not in scopes[-1] and not S()['players'];print('connect ok')
  assert g.locator('#text,#file,[data-act=sample],[data-act=web]').count()==0
  g.fill('#name','Ana');g.tap('[data-act=add]');assert 'Paste a Spotify playlist link' in g.inner_text('.err')
  for i,n in enumerate(['Ana','Ben']):
    g.fill('#name',n);g.fill('#url','https://open.spotify.com/playlist/'+'ab'[i]*22);g.tap('[data-act=add]');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={i+1}")
  g.locator('[data-act=edit]').first.tap();g.fill('#name','Anna');g.tap('[data-act=add]');assert S()['players'][0]['name']=='Anna' and len(S()['players'][0]['songs'])==40
  def rec():g.wait_for_timeout(600);m=g.locator('.replay .mini').bounding_box();g.touchscreen.tap(m['x']+m['width']/2,m['y']+m['height']/2);g.wait_for_timeout(600)
  back=lambda ms=1000:g.evaluate("""ms=>{const set=v=>{Object.defineProperty(document,'visibilityState',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))};set('hidden');const n=Date.now;Date.now=()=>n()+ms;set('visible');Date.now=n}""",ms)
  # asleep before the game: found when Start is tapped, and the game starts by itself on the way back
  mode[0]='asleep';g.tap('[data-act=begin]');g.wait_for_selector('text=Spotify is asleep');assert S()['screen']=='setup' and g.get_attribute('.bar a','href')=='spotify://';g.screenshot(path='/tmp/nap.png')
  back();g.wait_for_selector('text=Still asleep',timeout=9000);mode[0]='ok';back();g.wait_for_selector('[data-act=play]');print('asleep at start ok')
  size=lambda:g.evaluate("document.querySelector('.disc,.mini').getBoundingClientRect().width")
  # asleep in the middle of a game: the same song starts by itself on the way back
  mode[0]='asleep';song=S()['cur'];g.tap('[data-act=play]');g.wait_for_selector('text=Spotify is asleep');mode[0]='ok';n=len(plays);back();g.wait_for_selector('[data-act=gap]');g.wait_for_timeout(300);assert len(plays)==n+1 and S()['cur']==song
  # a long break: coming back finds out before anyone taps the record
  rec();mode[0]='asleep';back(5000);g.wait_for_timeout(400);assert g.locator('[data-act=play]').count();back(120000);g.wait_for_selector('text=Spotify is asleep');g.reload();g.wait_for_selector('text=Spotify is asleep');mode[0]='ok';back();g.wait_for_selector('[data-act=play]');assert S()['cur']==song;print('pause ok')
  g.tap('[data-act=play]');g.wait_for_selector('[data-act=gap]');g.wait_for_timeout(300);n=len(plays)
  small=size();rec();assert size()>small and g.locator('[data-act=gap]').count()==0 and len(plays)==n
  g.tap('[data-act=play]');g.wait_for_timeout(700);assert len(plays)==n+1 and not g.locator('.err').count() and S()['cur']==song
  g.locator('[data-act=gap]').first.tap();rec();mode[0]='silent';g.tap('[data-act=play]');g.wait_for_timeout(700);assert g.locator('[data-act=lock]').is_enabled() # the chosen spot is kept
  mode[0]='ok';g.tap('[data-act=lock]');g.tap(':is([data-act=next],[data-act=bank])');print('replay ok')
  # Spotify access is withdrawn in the middle of a game
  mode[0]='revoked';token({'access':'t','refresh':'r','until':0});g.reload();song=S()['cur'];g.tap('[data-act=play]');g.wait_for_selector('.err');rec()
  assert g.locator('[data-act=play]').count()==0;mode[0]='ok';g.tap('[data-act=signin]');g.wait_for_selector('[data-act=play]');assert S()['cur']==song;print('reconnect ok')
  g.tap('[data-act=askquit]');g.tap('[data-act=quit]');g.tap('[data-act=signout]');assert g.locator('#name').count()==0 and len(S()['players'])==2
  print('errors',errs)
