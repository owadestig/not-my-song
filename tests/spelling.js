// Which typed titles and artists count. Runs the real functions from index.html: node tests/spelling.js
const s=require('fs').readFileSync(__dirname+'/../index.html','utf8'),part=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
const {isTitle,isArtist}=new Function(part('const NOTE=','const norm=')+part('const tidy=','const listed=')+'return{isTitle,isArtist}')();
let bad=0;const t=(f,said,real,want)=>{if(f(said,real)!==want){bad++;console.log('WRONG',JSON.stringify(said),'for',JSON.stringify(real),'should be',want)}};
const T=(r,yes,no=[])=>{yes.forEach(x=>t(isTitle,x,r,true));no.forEach(x=>t(isTitle,x,r,false))},A=(r,yes,no=[])=>{yes.forEach(x=>t(isArtist,x,r,true));no.forEach(x=>t(isArtist,x,r,false))};
T("Don't Stop Believin'",['dont stop beliving','Don’t stop believing','DONT STOP BELEIVIN'],['stop','dont stop','Dont stop me now','']);
T('Hey Ya!',['hey ya','Hey yah','heyya'],['hey you there','ya']);
T("(I Can't Get No) Satisfaction - Mono Version",['satisfaction','i cant get no satisfaction','satisfacton'],['i cant','sat']);
T("Don't You (Forget About Me)",['dont you','dont you forget about me'],['forget it']);
T('Bohemian Rhapsody - Remastered 2011',['bohemian rapsody','Bohemian Rhapsody'],['rhapsody in blue','bohemian']);
T('Uptown Funk (feat. Bruno Mars)',['uptown funk','up town funk'],['funk']);
T('1999',['1999'],['1998','19']);T('Summer of \'69',['summer of 69'],['summer of 68','summer']);
T('Déjà Vu',['deja vu','Dejavu'],['vu']);T('Halo',['halo','hallo'],['hello there','hey']);T('Yellow',['yelow'],['hello']);T('ABC',['abc','A.B.C.'],['abd','ab']);
T('Rock & Roll',['rock and roll','rock & roll']);T('The Scientist',['scientist','the sientist']);T('Vårens första dag',['varens forsta dag']);
A('The Beatles',['beatles','the beetles','Beatels'],['the','stones','eagles band']);A('Mark Ronson, Bruno Mars',['bruno mars','mark ronson','Marc Ronson','bruno marz'],['mark','mars bar']);
A('Tyler, The Creator',['tyler the creator','tyler']);A('Earth, Wind & Fire',['earth wind and fire']);A("Guns N' Roses",['guns n roses','guns and roses'],['roses']);A('Beyoncé',['beyonce','Beyonse'],['bey']);A('AC/DC',['acdc','ac dc'],['abba']);A('U2',['u2'],['ub40','u']);A('Blink-182',['blink 182'],['blink 181']);
console.log(bad?bad+' wrong':'spelling ok');process.exit(bad?1:0);
