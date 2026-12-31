"""Finding the first release year, waiting briefly for it, never changing a judged card, and the Paste button."""
import os,json,re,time
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright as P
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
U='https://owadestig.github.io/not-my-song/';H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
asked=[];held=[];mode=['now']
def answer(r):
  q=parse_qs(urlparse(r.request.url).query)['q'][0];asked.append(q);name=re.search('track:"(.*?)"',q)[1];artist=re.search('artist:"(.*?)"',q)[1];top=int(q.split('-')[-1]);n=int(name.split()[-1])
  hit=lambda t,a,y:{'name':t,'artists':[{'name':a}],'album':{'release_date':f'{y}-01-01'}}
  items=[hit('Something Else','Nobody',1901),hit(name,'A Cover Band',1902)]+[hit(name+x,artist,y) for x,y in (('',1970+n),(' - Remastered',1990+n)) if y<=top]
  r.fulfill(headers=H,content_type='application/json',body=json.dumps({'tracks':{'items':items}}))
def h(r):
  u=r.request.url;J=lambda o:r.fulfill(headers=H,content_type='application/json',body=json.dumps(o))
  if u.startswith(U):return r.fulfill(content_type='text/html',body=open(ROOT+'index.html').read())
  if r.request.method=='OPTIONS':return r.fulfill(status=200,headers=H)
  if '/search' in u:return answer(r) if mode[0]=='now' else held.append(r)
  if '/playlists/' in u:
    k=u.split('/playlists/')[1][0];return J({'total':20,'items':[{'item':{'id':f'{k}{i:021d}','name':f'Tune {k} {i} - 2011 Remaster','artists':[{'name':'Band '+k},{'name':'Guest'}],'album':{'release_date':'2011'}}} for i in range(20)]})
  if '/devices' in u:return J({'devices':[{'id':'d','type':'Smartphone'}]})
  if '/me/player/play' in u:return r.fulfill(status=204,headers=H)
  r.abort()
with P() as p:
  c=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome')).new_context(viewport={'width':375,'height':740},has_touch=True,is_mobile=True,permissions=['clipboard-read','clipboard-write']);g=c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/*',h);g.goto(U)
  g.evaluate("localStorage['not-my-song-1-spotify']=JSON.stringify({access:'t',refresh:'r',until:Date.now()+9e6})");g.reload();S=lambda:json.loads(g.evaluate("localStorage['not-my-song-1']"));true=lambda k:1970+int(re.search(r'(\d+)\|',k)[1])
  g.evaluate("navigator.clipboard.writeText('milk, eggs')");g.tap('[data-act=paste]');g.wait_for_selector('.err');assert 'not a playlist link' in g.inner_text('.err')
  for i,n in enumerate(['Ana','Ben']):
    g.fill('#name',n);l='https://open.spotify.com/playlist/'+'ab'[i]*22+'?si=x';g.evaluate("l=>navigator.clipboard.writeText('Listen: '+l)",l);g.tap('[data-act=paste]');g.wait_for_function("l=>document.getElementById('url').value===l",arg=l);assert g.input_value('#name')==n
    g.tap('[data-act=add]');g.wait_for_function(f"document.querySelectorAll('[data-act=edit]').length=={i+1}")
  print('paste ok')
  g.tap('[data-act=begin]');g.wait_for_selector('[data-act=play]');s=S()
  for q in s['players']:assert s['deck'][q['tl'][0]]['y']==true(q['tl'][0]) # the first cards are right from the start
  g.wait_for_timeout(300);assert S()['deck'][S()['cur']]['y']==true(S()['cur']);g.tap('[data-act=play]');g.locator('[data-act=gap]').first.tap();g.tap('[data-act=lock]');assert g.inner_text('.verdict .big .yr')==str(true(S()['cur']))
  # a slow answer: locking waits for it, but not for long
  mode[0]='hold';g.tap(':is([data-act=next],[data-act=bank])');k=S()['cur'];g.tap('[data-act=play]');g.locator('[data-act=gap]').first.tap();g.wait_for_timeout(200);g.tap('[data-act=lock]');assert 'Locking in' in g.inner_text('.bar');assert g.locator('.verdict').count()==0
  mode[0]='now';answer(held.pop());g.wait_for_selector('.verdict');assert g.inner_text('.verdict .big .yr')==str(true(k));print('slow answer ok')
  # no answer in time: the known year is used, and a late answer never changes the result on screen
  mode[0]='hold';g.tap(':is([data-act=next],[data-act=bank])');k=S()['cur'];g.tap('[data-act=play]');g.locator('[data-act=gap]').first.tap();g.wait_for_timeout(200);t=time.time();g.tap('[data-act=lock]');g.wait_for_selector('.verdict');assert 1.5<time.time()-t<4;was=g.inner_text('.verdict');assert '2011' in was
  mode[0]='now';answer(held.pop());g.wait_for_timeout(500);assert g.inner_text('.verdict')==was and S()['dated'][k]==true(k) # but it is remembered for next time
  # a year fixed by hand always wins
  g.tap('summary');g.fill('#year','1999');g.tap('[data-act=fix]');assert S()['dated'][k]==1999 and S()['fixed'][k]
  print('late answer ok; lookups',len(asked),'errors',errs)
