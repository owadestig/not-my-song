import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
from playwright.sync_api import sync_playwright as P
import json
from urllib.parse import urlparse,parse_qs
U='https://owadestig.github.io/not-my-song/';H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'};plays=[];srch=[];sc=[];bad=[0]
SDK="window.Spotify={Player:function(o){this.l={};this.addListener=(e,f)=>{this.l[e]=f};this.connect=()=>{setTimeout(()=>o.getOAuthToken(t=>{window.tok=t;this.l.ready({device_id:'web1'})}),50);return Promise.resolve(true)};this.activateElement=()=>{window.act=(window.act||0)+1;return Promise.resolve()};this.disconnect=()=>{}}};window.onSpotifyWebPlaybackSDKReady()"
def h(r):
  u=r.request.url
  J=lambda o:r.fulfill(headers=H,content_type='application/json',body=json.dumps(o))
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if 'spotify-player.js' in u:return r.fulfill(content_type='text/javascript',body=SDK)
  if '/authorize' in u:a=parse_qs(urlparse(u).query);sc.append(a['scope'][0]);return r.fulfill(status=302,headers={'Location':a['redirect_uri'][0]+'?code=c&state='+a['state'][0]})
  if '/api/token' in u:return J({'access_token':'t2','refresh_token':'r','expires_in':3600})
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/search' in u:srch.append(u);return J({'tracks':{'items':[{'id':'q'*22}]}})
  if '/devices' in u:return J({'devices':[]})
  if '/me/player/play' in u:
    if bad[0]==2:return
    plays.append(u);return r.fulfill(status=404 if bad[0] else 204,headers=H)
  r.abort()
with P() as p:
  g=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True).new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h);g.goto(U)
  g.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");g.reload();g.tap('[data-act=sample]')
  def turn():
    g.tap('[data-act=play]');g.wait_for_selector('[data-act=gap]');g.wait_for_timeout(600);print(' ',plays[-1][-40:],'| links out:',g.locator('a.disc').count(),'| err:',g.locator('.err').all_inner_texts());g.locator('[data-act=gap]').first.tap();g.tap('[data-act=lock]');g.wait_for_timeout(700);o=g.inner_text('h2');g.screenshot(path='/tmp/v_%s.png'%o[0]);g.tap('[data-act=next]')
  g.tap('[data-act=begin]');turn();print('sample song looked up',len(srch));bad[0]=1;turn();bad[0]=0
  # a song that never started: the way back, with a sleeping, silent and working Spotify
  bad[0]=1;g.tap('[data-act=play]');g.wait_for_selector('.err');bad[0]=0;n=len(plays);g.tap('.replay [data-act=again]:not(.mini)');g.wait_for_timeout(400);assert len(plays)==n+1 and not g.locator('.err').count()
  m=g.locator('.replay .mini').bounding_box();g.touchscreen.tap(m['x']+m['width']/2,m['y']+m['height']/2);g.wait_for_timeout(300);assert len(plays)==n+2
  g.locator('[data-act=gap]').first.tap();g.screenshot(path='/tmp/replay.png');bad[0]=2;g.tap('.replay [data-act=again]:not(.mini)');assert 'Starting' in g.inner_text('.replay');assert g.locator('[data-act=lock]').is_enabled()
  g.wait_for_timeout(4300);assert 'No sound?' in g.inner_text('.replay');bad[0]=0
  g.tap('[data-act=lock]');g.tap('[data-act=next]');g.tap('[data-act=manual]');song=g.get_attribute('a.disc','href');g.tap('[data-act=playing]');g.tap('.replay [data-act=back]:not(.mini)');assert g.get_attribute('a.disc','href')==song;g.tap('[data-act=auto]');print('replay ok')
  g.tap('[data-act=askquit]');g.tap('[data-act=quit]');g.tap('[data-act=web][data-id="1"]');g.wait_for_selector('text=Ready. You don');print('scopes ok','streaming' in sc[0],g.evaluate('window.tok'),'players kept',g.locator('[data-act=edit]').count())
  g.tap('[data-act=begin]')
  for _ in range(4):turn()
  print('activated',g.evaluate('window.act')>0,'errors',errs)
