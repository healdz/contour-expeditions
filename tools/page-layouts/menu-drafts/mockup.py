import re,io,base64,os
from PIL import Image
S='/home/user/menu-mock4/';O='/home/user/mock4/'
pages=['index','trip-catalog','self-guided-trips','guided-trips','about','contact','customize','trips/swiss-via-alpina']
C={}
every=[f[:-5] for f in os.listdir(S) if f.endswith('.html')]+['trips/'+f[:-5] for f in os.listdir(S+'trips')]
def uri(p,w):
    if (p,w) in C: return C[p,w]
    if p.endswith('.svg'): d=open(S+p,'rb').read();m='svg+xml'
    else:
        i=Image.open(S+p).convert('RGB'); i.thumbnail((w,w)); b=io.BytesIO(); i.save(b,'JPEG',quality=62 if w<1000 else 70,progressive=True); d=b.getvalue();m='jpeg'
    C[p,w]=f'data:image/{m};base64,'+base64.b64encode(d).decode(); return C[p,w]
css=open(S+'assets/css/styles.css').read()
css=re.sub(r'url\((["\']?)\.\./(img/[^)"\']+)\1\)',lambda m:f'url("{uri("assets/"+m[2].split("?")[0],700)}")',css)
js=open(S+'assets/js/main.js').read(); rj=open(S+'review.js').read()
extra='''document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a||a.host!==location.host)return;var f=a.pathname.split("/").pop();if(f&&!/^(%s)(\\.html)?$/.test(f)){e.preventDefault();e.stopImmediatePropagation();alert("This page isn't in the mockup. The top menu looks the same on it.");}},true);'''%'|'.join(p.split('/')[-1] for p in pages)
for p in pages:
    s=open(S+p+'.html').read()
    head=s.split('</header>',1)[1].split('</section>',1)[0]
    big=set(re.findall(r'assets/img/photos/[\w-]+\.jpg',head))
    s=re.sub(r'(?:\.\./)?(assets/img/[\w/-]+\.(?:jpg|svg))',lambda m:m[0] if '/maps/' in m[1] or not os.path.exists(S+m[1]) else uri(m[1],1600 if m[1] in big else 640),s)
    s=re.sub(r'<link[^>]*styles\.css[^>]*>',lambda m:'<style>'+css+'</style>',s)
    s=re.sub(r'<script[^>]*src="[^"]*review\.js[^"]*"[^>]*></script>',lambda m:'<script>'+extra+rj+'</script>',s)
    s,n=re.subn(r'<script[^>]*src="[^"]*main\.js[^"]*"[^>]*></script>',lambda m:'<script>document.addEventListener("DOMContentLoaded",function(){'+js.replace('</script','<\\/script')+'\n});</script>',s)
    s=s.replace("Review copy: forms don't send.","Mockup of the new top menu.")
    s=re.sub('<title>[^<]*','<title>Top menu mockup',s)
    a,b_=s.split('id="review-go"',1);s=re.sub(r'(<option value="([^"]*)"[^>]*>[^<]*</option>)',lambda m:'' if m[2] in every and m[2] not in pages else m[1],a)+'id="review-go"'+b_
    open(O+p+'.html','w').write(s); print(p,n,len(s)//1000,'KB')
