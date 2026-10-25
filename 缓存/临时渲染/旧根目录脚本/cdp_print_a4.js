import http from 'node:http';
import fs from 'node:fs';
const out = process.argv[2];
http.get('http://127.0.0.1:9227/json', r => { let d=''; r.on('data', c => d+=c); r.on('end', () => {
  const t = JSON.parse(d)[0]; const ws = new WebSocket(t.webSocketDebuggerUrl); let id=0;
  ws.onmessage = e => { const m=JSON.parse(e.data); if(m.id===2){ fs.writeFileSync(out, Buffer.from(m.result.data,'base64')); ws.close(); }};
  ws.onopen = () => { ws.send(JSON.stringify({id:++id,method:'Page.enable'})); ws.send(JSON.stringify({id:++id,method:'Page.printToPDF',params:{landscape:false,displayHeaderFooter:false,printBackground:true,paperWidth:8.2677,paperHeight:11.6929,marginTop:0,marginBottom:0,marginLeft:0,marginRight:0,preferCSSPageSize:false}})); };
}); });
