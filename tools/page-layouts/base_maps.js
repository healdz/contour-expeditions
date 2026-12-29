// Renders the clean base maps and the routes (in map pixels) for the page layout previews.
// Serve a folder on port 8770 holding base_maps.html (as base.html), node_modules/maplibre-gl and pmtiles, packs/ (the two
// portugal-fishermens-trail .pmtiles files from the maps branch), app (link) and style.json (the app style with {MAP} and {MAPFILES} replaced).
// Usage: node base_maps.js <output folder>. Then run base_maps_large.js for the zoomed-in pieces (maps/detail).
const {chromium}=require('playwright'),fs=require('fs');
const R=__dirname+'/../trip-sheets/',OUT=process.argv[2];
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const res={};
for(const w of ['alentejo','algarve','full']){
 const route=JSON.parse(fs.readFileSync(R+`fishermens/route-${w}.json`)),cfg=JSON.parse(fs.readFileSync(R+`daymaps-fishermens-${w}.json`));
 const p=await b.newPage({viewport:{width:1000,height:1250},deviceScaleFactor:2});p.on('pageerror',e=>console.log(e.message));
 await p.goto('http://127.0.0.1:8770/base.html');
 res[w]=await p.evaluate(async({lines,pts,w})=>{
  maplibregl.addProtocol('pmtiles',new pmtiles.Protocol().tile);
  const st=await(await fetch('style.json')).json();
  const hide=/place|contour|ridge|building|track|path|poi|pass|peak|hut|stream|lift|rail/;
  st.layers=st.layers.filter(l=>!hide.test(l.id));
  const all=lines.flat(),lat=all.map(c=>c[0]),lng=all.map(c=>c[1]);
  const bb=[[Math.min(...lng),Math.min(...lat)],[Math.max(...lng),Math.max(...lat)]];
  const m=window.map=new maplibregl.Map({container:'m',style:st,bounds:bb,fitBoundsOptions:{padding:w=='algarve'?{top:110,bottom:130,left:70,right:90}:{top:90,bottom:90,left:90,right:90}},fadeDuration:0,preserveDrawingBuffer:true});
  await new Promise(r=>m.once('load',r));
  const over=m.project([-8.39,37.4]).x-1000; if(over<0)m.panBy([over,0],{animate:false});
  const water=st.layers.find(l=>l.id=='water').paint['fill-color'];const box=(a,b,c,d)=>[[[a,b],[c,b],[c,d],[a,d],[a,b]]];
  m.addSource('s',{type:'geojson',data:{type:'MultiPolygon',coordinates:[box(-13,34,-9.265,40),box(-13,34,-4,36.795)]}});m.addLayer({id:'s',type:'fill',source:'s',paint:{'fill-color':typeof water=='string'?water:'#a9cfe4','fill-antialias':false}});
  await new Promise(r=>m.once('idle',r));
  const pr=c=>{const q=m.project([c[1],c[0]]);return[+q.x.toFixed(1),+q.y.toFixed(1)]};
  const simp=l=>{const o=[l[0]];for(const q of l){const a=o[o.length-1];if(Math.hypot(q[0]-a[0],q[1]-a[1])>1.3)o.push(q)}o.push(l[l.length-1]);return o};
  return{lines:lines.map(l=>simp(l.map(pr))),pts:pts.map(q=>[q[0],...pr([q[1],q[2]]),q[3],q[4]])}
 },{lines:route.map(d=>d.coords),pts:cfg.pts,w});
 res[w].days=route.map(d=>d.day);
 await p.screenshot({path:`${OUT}/map-${w}.jpg`,type:'jpeg',quality:72});await p.close()}
fs.writeFileSync(OUT+'/maps.json',JSON.stringify(res));await b.close()})()
