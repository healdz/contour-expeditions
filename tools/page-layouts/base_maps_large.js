// Renders the detailed map pieces used when a guest zooms in: the same frame as base_maps.js, two zoom levels closer
// (4000 x 5000 px), with town names, contours, tracks and paths, cut into 16 pieces so only the visible ones load.
// Usage: node base_maps_large.js <folder set up as described in base_maps.js> <output folder>
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const R=__dirname+'/../trip-sheets/',[,,SITE,OUT]=process.argv;
http.createServer((q,r)=>{const f=path.join(SITE,decodeURIComponent(q.url.split('?')[0]));let b;try{b=fs.readFileSync(f)}catch(e){r.writeHead(404);return r.end()}
 const t={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'}[path.extname(f)]||'application/octet-stream',m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');
 if(m){const a=+m[1],z=Math.min(m[2]?+m[2]:b.length-1,b.length-1);r.writeHead(206,{'Content-Type':t,'Content-Range':`bytes ${a}-${z}/${b.length}`});return r.end(b.subarray(a,z+1))}
 r.writeHead(200,{'Content-Type':t});r.end(b)}).listen(8770,'127.0.0.1');
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const w of ['alentejo','algarve','full']){
 const route=JSON.parse(fs.readFileSync(R+`fishermens/route-${w}.json`)),cfg=JSON.parse(fs.readFileSync(R+`daymaps-fishermens-${w}.json`));
 const p=await b.newPage({viewport:{width:4000,height:5000}});p.on('pageerror',e=>console.log(e.message));p.setDefaultTimeout(550000);
 await p.goto('http://127.0.0.1:8770/base.html');
 const first=await p.evaluate(async({lines,names,w})=>{
  maplibregl.addProtocol('pmtiles',new pmtiles.Protocol().tile);
  const st=await(await fetch('style.json')).json();
  const drop=/ridge|poi|pass|peak|hut|lift|rail|contour-label|stream-label/;st.layers=st.layers.filter(l=>!drop.test(l.id));
  const place=st.layers.find(l=>l.id=='place'),not=['!',['in',['get','name'],['literal',names]]];place.filter=place.filter?['all',place.filter,not]:not; // the page adds its own labels for these
  const water=st.layers.find(l=>l.id=='water').paint['fill-color'],box=(a,b,c,d)=>[[[a,b],[c,b],[c,d],[a,d],[a,b]]];
  st.sources.s={type:'geojson',data:{type:'MultiPolygon',coordinates:[box(-13,34,-9.265,40),box(-13,34,-4,36.795)]}};
  st.layers.push({id:'s',type:'fill',source:'s',paint:{'fill-color':typeof water=='string'?water:'#a9cfe4','fill-antialias':false}});
  const all=lines.flat(),lat=all.map(c=>c[0]),lng=all.map(c=>c[1]),bb=[[Math.min(...lng),Math.min(...lat)],[Math.max(...lng),Math.max(...lat)]];
  const small=new maplibregl.Map({container:'m',style:{version:8,sources:{},layers:[]},bounds:bb,fitBoundsOptions:{padding:w=='algarve'?{top:110,bottom:130,left:70,right:90}:{top:90,bottom:90,left:90,right:90}}});
  await new Promise(r=>small.once('load',r));
  const over=small.project([-8.39,37.4]).x-1000;if(over<0)small.panBy([over,0],{animate:false});
  const center=small.getCenter(),zoom=small.getZoom();small.remove();
  const el=document.getElementById('m');el.style.width='4000px';el.style.height='5000px';
  const m=new maplibregl.Map({container:'m',style:st,center,zoom:zoom+2,fadeDuration:0,preserveDrawingBuffer:true,maxCanvasSize:[8192,8192]});
  await new Promise(r=>m.once('idle',r));
  const q=m.project([lines[0][0][1],lines[0][0][0]]);return[q.x/4,q.y/4,zoom]
 },{lines:route.map(d=>d.coords),names:cfg.pts.map(q=>q[0]),w});
 console.log(w,first);
 for(let i=0;i<16;i++){const x=i%4,y=i>>2;await p.screenshot({path:`${OUT}/map-${w}-${x}${y}.jpg`,type:'jpeg',quality:70,clip:{x:x*1000,y:y*1250,width:1000,height:1250}})}
 await p.close()}
await b.close();process.exit()})()
