const {chromium}=require('playwright');const fs=require('fs');
const svg=fs.readFileSync('/tmp/brand/contour-logo.svg','utf8');
const O='/tmp/brand/Contour Expeditions Logo/';
const mark=(sz,id)=>svg.replace('<svg ',`<svg width="${sz}" height="${sz}" `).replace(/id="c"/,`id="${id}"`).replace('url(#c)',`url(#${id})`);
const font=`<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&display=swap" rel="stylesheet">`;
const lock=(h,color,sub)=>`<div id="x" style="display:inline-flex;align-items:center;gap:${h*0.28}px;padding:${h*0.12}px">${mark(h,'m'+h)}<div style="font-family:Oswald,sans-serif;text-transform:uppercase;line-height:1;color:${color}"><div style="font-size:${h*0.46}px;letter-spacing:.12em;font-weight:500">Contour</div><div style="font-size:${h*0.22}px;letter-spacing:.36em;color:${sub};margin-top:${h*0.08}px">Expeditions</div></div></div>`;
(async()=>{const b=await chromium.launch();
async function shot(html,file,{scale=1,transparent=true,bg='transparent'}={}){
 const p=await b.newPage({deviceScaleFactor:scale,viewport:{width:2400,height:1200}});
 await p.setContent(`<html><head>${font}</head><body style="margin:0;background:${bg}">${html}</body></html>`,{waitUntil:'networkidle'});
 await p.evaluate(()=>document.fonts.ready);
 const el=await p.$('#x');await el.screenshot({path:O+file,omitBackground:transparent});await p.close();}
for(const s of [256,512,1024,2048]) await shot(`<div id="x" style="width:${s}px;height:${s}px">${mark(s,'s'+s)}</div>`,`Logo mark ${s}px (transparent).png`);
await shot(`<div id="x" style="width:1024px;height:1024px;background:#fff;display:flex;align-items:center;justify-content:center">${mark(860,'w')}</div>`,'Logo mark on white 1024px.png',{transparent:false,bg:'#fff'});
// email signature: 60px tall lockup rendered at 3x for sharpness
await shot(lock(60,'#1f2326','#6b747a'),'Email signature logo (transparent).png',{scale:3});
await shot(`<div style="background:#fff;display:inline-block">${lock(60,'#1f2326','#6b747a').replace('id="x"','id="x" ').replace('display:inline-flex','display:inline-flex;background:#fff')}</div>`,'Email signature logo (white).png',{scale:3,transparent:false,bg:'#fff'});
await shot(lock(200,'#1f2326','#6b747a'),'Logo with name, large (transparent).png',{scale:2});
await b.close()})()
