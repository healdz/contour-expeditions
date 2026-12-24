import json
S=[ # in, out, seconds on screen, crossfade
 (2.75,4.0,1.1,0),(5.12,5.22,.8,0),(7.0,10.4,2.9,0),
 (10.4,10.72,.35,0),(17.7,21.3,3.0,.2),(30.0,34.0,3.0,0),(34.9,37.3,2.6,0),
 (37.3,39.0,1.7,0),(46.7,48.2,1.3,0),(48.9,51.85,2.2,0),
 (53.0,54.3,1.0,0),(63.35,64.9,1.2,0),(65.5,68.7,1.8,0),(80.3,82.6,2.0,0)]
clips=[dict(src="b.mov",i=a,o=b,d=d,**({"xf":x} if x else {})) for a,b,d,x in S]
intro=2.0; st=[intro]
for c in clips: st.append(round(st[-1]+c["d"],3))
p=lambda t,x,y:[t,x/721,y/1568]
T=[(0,[p(3.15,290,335)]),(2,[p(7.33,626,1410)]),(3,[p(10.62,215,1465)]),(4,[p(19.2,271,226)]),
 (5,[p(30.45,80,1220),p(33.55,380,1220)]),(6,[p(35.2,445,636)]),(7,[p(37.5,360,1465)]),(8,[p(47.0,274,226)]),
 (9,[p(49.12,360,1150),p(50.0,360,600)]),(10,[p(53.25,504,1465)]),(11,[p(63.62,80,427)]),(11,[p(64.41,80,1027)]),
 (12,[p(65.72,400,1300),p(66.5,400,400)]),(13,[p(80.59,80,760)]),(13,[p(81.16,80,915)]),(13,[p(81.75,80,1223)])]
C=[(st[0]-.1,st[3],"Enter your trip code","You'll find it in your booking email"),
 (st[3],st[4]+1.6,"See your whole route","On the map, even without signal"),
 (st[4]+1.6,st[6],"Check the climbs","Drag along the elevation profile"),
 (st[6],st[7],"Find stops along the way","Lunch spots, swims and viewpoints"),
 (st[7],st[10],"Read your trip sheet","Your full day-by-day guide"),
 (st[10],st[14],"Pack with the checklist","Tick things off as you go")]
base=dict(fps=30,assets=".",intro=intro,end=2.7,clips=clips,touches=[dict(clip=c,pts=q) for c,q in T],caps=[dict(t0=a,t1=b,title=t,sub=s) for a,b,t,s in C])
json.dump({**base,"w":1080,"h":1920,"phone":[210,410,660],"text":[540,190,980,1],"titleSize":88,"subSize":42},open("v.json","w"))
json.dump({**base,"w":1920,"h":1080,"phone":[1250,52,448],"text":[170,500,960,0],"titleSize":108,"subSize":46},open("h.json","w"))
