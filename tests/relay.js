const a=require('aedes')(),h=require('http').createServer(),{WebSocketServer,createWebSocketStream}=require('ws');
new WebSocketServer({server:h}).on('connection',w=>{const s=createWebSocketStream(w);s.on('error',()=>{});a.handle(s)});h.listen(9001,'127.0.0.1');
a.on('publish',(p,c)=>{if(c)require('fs').appendFileSync('/tmp/relay.log',p.topic+' '+p.payload.toString().slice(0,60)+'\n')});
