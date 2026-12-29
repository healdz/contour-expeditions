// Trip page maps for the mountain trips: a base picture, 16 detailed pieces for zooming in, and the route in map units.
// Frame: 1600 x 2000 units with the route inside the middle 800 x 1000, so it can be shown in wide and tall boxes.
// (The Fishermen's Trail maps come from base_maps.js and base_maps_large.js: 1000 x 1250 units, open sea on the left.)
// Usage: node site_maps.js <folder> <repo assets folder> [key ...]
//   <folder> holds node_modules (maplibre-gl, pmtiles), packs/ (the .pmtiles files from the maps branch) and app (link to app/)
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const R=path.join(__dirname,'../trip-sheets/'),[,,SITE,OUT,...ONLY]=process.argv,B='http://127.0.0.1:8770/';
const pin=(n,lat,lng,k)=>[n,lat,lng,k];
const TRIPS=[
 ['swiss-via-alpina','classic','swiss-via-alpina','route.json','daymaps-swiss-via-alpina.json'],
 ['dolomites-hut-to-hut','vajolet','dolomites-hut-to-hut','vajolet-loop/route.json','daymaps-vajolet-loop.json'],
 ...['lakes','vindio','grand'].map(k=>['picos-de-europa',k,'picos-de-europa',`picos/route-${k}.json`]),
 ['slovenia-julian-alps','summit','slovenia-julian-alps','julian/route-summit.json'],
];
http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);
 if(u=='/'){r.writeHead(200,{'Content-Type':'text/html'});return r.end('<!doctype html><link rel=stylesheet href="node_modules/maplibre-gl/dist/maplibre-gl.css"><style>body{margin:0}.maplibregl-control-container{display:none}</style><div id=m></div><script src="node_modules/maplibre-gl/dist/maplibre-gl.js"></script><script src="node_modules/pmtiles/dist/pmtiles.js"></script>')}
 let b;try{b=fs.readFileSync(path.join(SITE,u))}catch(e){r.writeHead(404);return r.end()}
 const t={'.js':'text/javascript','.css':'text/css','.json':'application/json'}[path.extname(u)]||'application/octet-stream',m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');
 if(m){const a=+m[1],z=Math.min(m[2]?+m[2]:b.length-1,b.length-1);r.writeHead(206,{'Content-Type':t,'Content-Range':`bytes ${a}-${z}/${b.length}`});return r.end(b.subarray(a,z+1))}
 r.writeHead(200,{'Content-Type':t});r.end(b)}).listen(8770,'127.0.0.1');
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const done={};
for(const [slug,key,area,rf,cf] of TRIPS){
 if(ONLY.length&&!ONLY.includes(key))continue;
 const route=JSON.parse(fs.readFileSync(R+rf));
 let pts;
 if(cf)pts=JSON.parse(fs.readFileSync(R+cf)).pts;
 else{ // day starts and ends, named in the route file
  pts=[];route.forEach((d,i)=>{const n=[].concat(d.names);const add=(name,c,k)=>{if(!pts.some(q=>q[0]==name))pts.push(pin(name,c[0],c[1],k))};
   if(!i)add(n[0],d.coords[0],'start');add(n[n.length-1],d.coords[d.coords.length-1],i==route.length-1?'start':'hut')})}
 const style=JSON.parse(fs.readFileSync(path.join(SITE,`app/assets/map/ContourMap.bundle/${area}/style.json`),'utf8').replaceAll('{MAPFILES}',B+'packs').replaceAll('{MAP}',B+'app/assets/map/ContourMap.bundle'));
 let frame=null;const jobs=[[1600,2000,0],[3200,4000,1]];
 for(const [W,H,z] of jobs){
  const p=await b.newPage({viewport:{width:W,height:H}});p.setDefaultTimeout(280000);p.on('pageerror',e=>console.log(key,e.message));
  await p.goto(B);
  const res=await p.evaluate(async({style,lines,lifts,pts,W,H,z,frame})=>{
   maplibregl.addProtocol('pmtiles',new pmtiles.Protocol().tile);
   const drop=z?/poi|contour-label|stream-label|lift-label/:/poi|label|place|path|track|pass|peak|hut|stream|building|ridge/;
   style.layers=style.layers.filter(l=>!drop.test(l.id));
   const names=pts.map(q=>q[0]);for(const l of style.layers)if(/^(place|pass|peak|hut-label)$/.test(l.id)){const not=['!',['in',['get','name'],['literal',names]]];l.filter=l.filter?['all',l.filter,not]:not}
   const el=document.getElementById('m');el.style.width=W+'px';el.style.height=H+'px';
   if(!frame){const all=lines.concat(lifts).flat(),lat=all.map(c=>c[0]),lng=all.map(c=>c[1]);
    frame={bounds:[[Math.min(...lng),Math.min(...lat)],[Math.max(...lng),Math.max(...lat)]],fitBoundsOptions:{padding:{top:500,bottom:500,left:400,right:400}}}}
   const m=new maplibregl.Map({container:'m',style,...frame,fadeDuration:0,preserveDrawingBuffer:true,maxCanvasSize:[8192,8192]});
   await new Promise(r=>m.once('idle',r));
   const pr=c=>{const q=m.project([c[1],c[0]]);return[+(q.x).toFixed(1),+(q.y).toFixed(1)]};
   const simp=l=>{const o=[l[0]];for(const q of l){const a=o[o.length-1];if(Math.hypot(q[0]-a[0],q[1]-a[1])>1)o.push(q)}o.push(l[l.length-1]);return o};
   const c=m.getCenter();
   return{frame:{center:[c.lng,c.lat],zoom:m.getZoom()},lines:lines.map(l=>simp(l.map(pr))),lifts:lifts.map(l=>l.map(pr)),pts:pts.map(q=>[q[0],...pr([q[1],q[2]]),q[3]])}
  },{style,lines:route.map(d=>d.coords),lifts:route.filter(d=>d.lift).map(d=>d.lift.coords||[d.lift.a,d.lift.b]),pts,W,H,z,frame});
  const base=`${OUT}/img/maps/${slug}-${key}`;
  if(!z){frame={center:res.frame.center,zoom:res.frame.zoom+1};console.log(key,'zoom',res.frame.zoom.toFixed(2),JSON.stringify(res.pts.map(q=>q[0])));
   (done[slug]=done[slug]||{})[key]={size:[W,H],lines:res.lines,lifts:res.lifts,days:route.map(d=>d.day),pts:res.pts};
   await p.screenshot({path:base+'.jpg',type:'jpeg',quality:68})}
  else for(let i=0;i<16;i++){const x=i%4,y=i>>2;await p.screenshot({path:`${base}-${x}${y}.jpg`,type:'jpeg',quality:60,clip:{x:x*W/4,y:y*H/4,width:W/4,height:H/4}})}
  await p.close()}
}
for(const s in done){const f=`${OUT}/data/maps/${s}.json`;let j={};try{j=JSON.parse(fs.readFileSync(f))}catch(e){}fs.writeFileSync(f,JSON.stringify({...j,...done[s]}))}
await b.close();process.exit()})()
