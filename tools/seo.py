"""SEO del sitio: títulos, canonicals, migas, datos estructurados y "Sigue leyendo".
Ejecutar desde la raíz tras publicar un artículo. Se puede repetir sin duplicar nada."""
import re,json,glob,os,math,html
from collections import Counter,defaultdict
from PIL import Image
B='https://amurashop.es'
T=json.load(open('tools/titulos_seo.json'))
BL={'b1':'carga-baterias-infraestructura-coches-electricos','b2':'comparativas-coches-electricos-chinos','b3':'comprar-primer-electrico','b4':'lanzamientos-coches-electricos-chinos-2027','b5':'marcas-modelos-chinos-2027'}
BN={BL['b1']:'Carga y baterías',BL['b2']:'Comparativas',BL['b3']:'Comprar tu primer eléctrico',BL['b4']:'Próximos lanzamientos',BL['b5']:'Marcas y modelos'}
files=['index.html']+sorted(glob.glob('pages/*.html')+glob.glob('policies/*.html')+glob.glob('blogs/*.html')+glob.glob('blogs/*/*.html'))
esc=lambda t:html.escape(t,quote=True)
st=Counter()
def path(f): return '/' if f=='index.html' else '/'+f[:-5]
def key(f):
    if f=='index.html': return '/'
    n=os.path.basename(f)[:-5]
    for k,v in BL.items():
        if f=='blogs/%s.html'%v: return k
        if f=='blogs/%s-page-2.html'%v: return k+'-2'
    return n
def visible(s):
    m=re.search(r'<main\b.*?</main>',s,re.S); x=m.group(0) if m else s
    x=re.sub(r'<(script|style|svg)\b.*?</\1>',' ',x,flags=re.S); return html.unescape(re.sub(r'<[^>]+>',' ',x))
SRC={f:open(f,encoding='utf8').read() for f in files}
arts=[f for f in files if f.count('/')==2]
H1={f:re.sub(r'\s+',' ',html.unescape(re.search(r'article-template__title">(.*?)</h1>',SRC[f],re.S).group(1))).strip() for f in arts}
# --- relacionados por similitud (tf-idf de título + texto) ---
SW=set('para como esta este entre desde hasta sobre puede pueden cada coche coches electrico eléctrico electricos eléctricos chino chinos españa amura guia guía más datos precio precios según cuando donde también'.split())
def toks(f):
    b=re.sub(r'<div class="amura-relacionados.*?</div><!--/rel-->','',SRC[f],flags=re.S)
    return Counter(w for w in re.findall(r'[a-záéíóúñ0-9+]{2,}',(H1[f]+' ')*6+visible(b),re.I) if len(w)>2 and w.lower() not in SW)
TK={f:Counter({k.lower():v for k,v in toks(f).items()}) for f in arts}
DF=Counter(w for f in arts for w in TK[f]); N=len(arts)
V={}
for f in arts:
    v={w:(1+math.log(c))*math.log(N/DF[w]) for w,c in TK[f].items() if DF[w]<N}; n=math.sqrt(sum(x*x for x in v.values())); V[f]={w:x/n for w,x in v.items()}
sim=lambda a,b:sum(x*V[b].get(w,0) for w,x in V[a].items())
REL={f:sorted((g for g in arts if g!=f),key=lambda g:-sim(f,g))[:4] for f in arts}
for g in arts:   # cada artículo recibe al menos 3 enlaces de otros
    while sum(g in r for r in REL.values())<3:
        c=[f for f in arts if f!=g and g not in REL[f] and len(REL[f])<6]; REL[max(c,key=lambda f:sim(f,g))].append(g)
RELCSS='<style>.amura-relacionados{font-size:16px;max-width:820px;margin:36px auto 8px;padding:0 20px;font-family:inherit}.amura-relacionados h2{font-size:22px;font-weight:700;margin:0 0 12px;color:#0d1b2a}.amura-relacionados ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}@media(min-width:750px){.amura-relacionados ul{grid-template-columns:1fr 1fr}}.amura-relacionados a{display:block;padding:14px 16px;border:1px solid #e2e8f0;border-radius:12px;color:#0d1b2a;font-weight:600;line-height:1.4;text-decoration:none}.amura-relacionados a:hover{border-color:#15803d;color:#15803d}</style>'
def rel(t,fs): return RELCSS+'<h2>'+t+'</h2><ul>'+''.join('<li><a href="%s">%s</a></li>'%(path(g),esc(H1[g])) for g in fs)+'</ul>'
TOOLS='''<li><a class="amura-foot__link" href="/pages/planificador-ruta-coche-electrico">Planificador de ruta</a></li>
<li><a class="amura-foot__link" href="/pages/tipos-conectores-tiempos-carga-coche-electrico">Tiempos de carga</a></li>
<li><a class="amura-foot__link" href="/pages/cuidado-bateria-coche-electrico">Cuidar la batería</a></li>
<li><a class="amura-foot__link" href="/pages/como-ahorrar-coche-electrico">Ahorrar en la recarga</a></li>'''
size={}
for f in files:
    s=SRC[f];k=key(f);url=B+(path(f) if f!='index.html' else '/')
    # títulos y descripciones
    if k in T:
        t=T[k][0]; t2=t if '| Amura' in t or 'Amura' in t else (t+' | Amura')
        s=re.sub(r'<title>.*?</title>',lambda m:'<title>'+esc(t2)+'</title>',s,count=1,flags=re.S); st['title']+=1
        s=re.sub(r'<meta content="[^"]*" (property="og:title"|name="twitter:title")/>',lambda m:'<meta content="%s" %s/>'%(esc(t2),m.group(1)),s)
        d=T[k][1] if len(T[k])>1 else None
        if d:
            if 'name="description"' in s: s=re.sub(r'<meta content="[^"]*" (name="description"|property="og:description"|name="twitter:description")/>',lambda m:'<meta content="%s" %s/>'%(esc(d),m.group(1)),s)
            else: s=s.replace('</title>','</title>\n<meta content="%s" name="description"/>'%esc(d),1)
            st['desc']+=1
    # páginas 2: canonical y og:url propios
    if k.endswith('-2') and f.startswith('blogs/') and f.count('/')==1:
        s=s.replace(B+'/blogs/'+BL[k[:2]]+'?page=2',url); st['canon']+=1
        s=re.sub(r'(<h1\b[^>]*>)(.*?)(</h1>)',lambda m:m.group(0) if 'página 2' in m.group(2) else m.group(1)+m.group(2).rstrip()+' (página 2)'+m.group(3),s,count=1,flags=re.S)
    # H1 heredado y oculto de Shopify
    if f.startswith('pages/') and len(re.findall(r'<h1\b',s))>1:
        s,n=re.subn(r'<h1 class="main-page-title page-title h0">.*?</h1>\n?','',s,count=1,flags=re.S); st['h1']+=n
        if k=='comparador-coches-electricos': pass
    if k=='contacto': s=s.replace('  .shopify-policy__container h1:first-child,\n  main h1:first-of-type,\n','')
    if k=='sobre-nosotros': s=s.replace('<h1>Impulsando la nueva era de la movilidad</h1>','<h2>Impulsando la nueva era de la movilidad</h2>').replace('.about-header h1','.about-header h2')
    s=s.replace('href="/pages/calculadora"','href="/pages/calculadora-coche-electrico"')
    # restos de Shopify
    s,n=re.subn(r'<link href="/blogs/[^"]+\.atom"[^>]*/>\n?','',s);st['atom']+=n
    s=re.sub(r'<meta data-currency="EUR"[^>]*id="in-context-paypal-metadata"/>\n?','',s)
    s=re.sub(r'<style id="shopify-accelerated-checkout-cart">.*?</style>\n?','',s,flags=re.S)
    s=s.replace('<script defer="defer" src="/assets/theme/search-form.js"></script>\n','')
    s=re.sub(r'\n{4,}','\n\n',s)
    s=re.sub(r'(</span>\s*)Share(\s*</(?:button|summary)>)',r'\1Compartir\2',s)
    s=s.replace('Regresar al blog','Ver todas las guías de '+BN[f.split('/')[1]].lower()) if f in arts else s
    # correo legible para Google (evita /cdn-cgi/l/email-protection)
    if 'info@amurashop.es' in s and '<!--email_off-->' not in s and f!='index.html':
        s=re.sub(r'(<body\b[^>]*>)',r'\1<!--email_off-->',s,count=1).replace('</body>','<!--/email_off--></body>',1);st['email']+=1
    # pie: páginas huérfanas
    if 'amura-foot__link" href="/pages/planificador-ruta' not in s:
        s=s.replace('<li><a class="amura-foot__link" href="/pages/calculadora-coche-electrico">Calculadora de ahorro</a></li>','<li><a class="amura-foot__link" href="/pages/calculadora-coche-electrico">Calculadora de ahorro</a></li>\n'+TOOLS,1)
        s=s.replace('<li><a class="amura-foot__link" href="/pages/contacto">Contacto</a></li>','<li><a class="amura-foot__link" href="/pages/contacto">Contacto</a></li>\n<li><a class="amura-foot__link" href="/pages/soporte-coches-electricos">Soporte</a></li>\n<li><a class="amura-foot__link" href="/pages/sobre-nosotros">Sobre nosotros</a></li>',1);st['pie']+=1
    # relacionados
    s=re.sub(r'<div class="amura-relacionados">.*?</div><!--/rel-->','',s,flags=re.S)
    if f in arts:
        s=s.replace('<div class="article-template__back','<div class="amura-relacionados">'+rel('Sigue leyendo',REL[f])+'</div><!--/rel--><div class="article-template__back',1);st['rel']+=1

    # datos estructurados
    def ld(m):
        try:o=json.loads(m.group(2))
        except Exception:return m.group(0)
        if o.get('@type')=='BreadcrumbList': return ''
        if 'Article' in str(o.get('@type')):
            o['@context']='https://schema.org'
            if '@id' in o:o['@id']=url+'#article'
            if isinstance(o.get('image'),str) and o['image'].startswith('/'):o['image']=B+o['image']
            if f in arts:
                o.pop('articleBody',None);o['inLanguage']='es-ES'
            if o.get('author',{}).get('@type')=='Organization':o['author']={'@type':'Person','name':'Francisco Julián Sánchez','url':B+'/pages/sobre-el-autor'}
            o['publisher']={'@type':'Organization','@id':B+'/#organization','name':'Amura Movilidad Eléctrica','url':B+'/','logo':{'@type':'ImageObject','url':B+'/assets/img/amura-logo-oscuro.png'}}
        if o.get('@type')=='Organization' and f=='index.html':
            o['@id']=B+'/#organization';o['logo']=B+'/assets/img/amura-logo-oscuro.png'
            o['sameAs']=['https://www.youtube.com/@amuramovilidad','https://x.com/amuramovilidad','https://www.instagram.com/amuramovilidad','https://www.tiktok.com/@amuramovilidad']
        return m.group(1)+json.dumps(o,ensure_ascii=False).replace('</','<\\/')+m.group(3)
    s=re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)',ld,s,flags=re.S)
    s=re.sub(r'<script data-amura="(?:bc|ws)"[^>]*>.*?</script>\n?','',s,flags=re.S)
    add=[]
    if f=='index.html': add.append(('ws',{'@context':'https://schema.org','@type':'WebSite','@id':B+'/#website','url':B+'/','name':'Amura Movilidad Eléctrica','alternateName':'Amura','inLanguage':'es-ES','publisher':{'@id':B+'/#organization'}}))
    else:
        c=[('Inicio',B+'/')]
        if f in arts: b=f.split('/')[1]; c+=[(BN[b],B+'/blogs/'+b),(H1[f],url)]
        elif f.startswith('pages/') and '-vs-' in k: c+=[('Comparador',B+'/pages/comparador-coches-electricos'),(T[k][0] if k in T else re.search(r'<title>\s*(.*?)(?::|\||</title>)',s,re.S).group(1).strip(),url)]
        else: c+=[(html.unescape(re.sub(r'\s+',' ',re.search(r'<title>(.*?)</title>',s,re.S).group(1))).split(' | ')[0].strip(),url)]
        add.append(('bc',{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':u} for i,(n,u) in enumerate(c)]}))
    for a,o in add: s=s.replace('</head>','<script data-amura="%s" type="application/ld+json">%s</script>\n</head>'%(a,json.dumps(o,ensure_ascii=False)),1)
    # comparativas "X vs Y": título completo
    if f.startswith('pages/') and '-vs-' in k:
        h=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',re.search(r'<h1\b.*?</h1>',s,re.S).group(0)))).strip(); t2=h.split(':')[0].strip()+': precio, autonomía y ayudas'
        if len(t2)<=55:t2+=' | Amura'
        s=re.sub(r'<title>.*?</title>',lambda m:'<title>'+esc(t2)+'</title>',s,count=1,flags=re.S)
        s=re.sub(r'<meta content="[^"]*" (property="og:title"|name="twitter:title")/>',lambda m:'<meta content="%s" %s/>'%(esc(t2),m.group(1)),s);st['vs']+=1
        a,b=[x.strip() for x in t2.split(':')[0].split(' vs ')]
        def score(g,n): 
            n=re.sub(r'(?i)leapmotor |byd |xpeng |zeekr |smart |mg | ev| electric| evo','',n).strip(); return visible(SRC[g]).count(n)+12*(n.lower() in H1[g].lower())
        pick=[]
        for n in(a,b):
            for g in sorted(arts,key=lambda g:-score(g,n))[:2]:
                if g not in pick:pick.append(g)
        for g in arts:
            if 'programa-auto-plus' in g and g not in pick:pick.append(g)
        i=s.find('<h2>Más comparaciones</h2>')
        if i>0:s=s[:i]+'<div class="amura-relacionados">'+rel('Guías de estos modelos',pick)+'</div><!--/rel-->'+s[i:];st['vsrel']+=1
    # width/height en imágenes locales
    def img(m):
        t=m.group(0)
        if 'width=' in t:return t
        q=re.search(r'src="/(assets/img/[^"?]+)',t)
        if not q or not os.path.exists(q.group(1)):return t
        p=q.group(1)
        if p not in size:
            try:size[p]=Image.open(p).size
            except Exception:size[p]=None
        if not size[p]:return t
        st['img']+=1;ext='' if re.search(r'style="[^"]*height|class="amura-(logo|foot)',t) else ''
        return t[:4]+' width="%d" height="%d"'%size[p]+t[4:]
    if f in arts: s=re.sub(r'<img\b[^>]*>',img,s)
    SRC[f]=s;open(f,'w',encoding='utf8').write(s)
print(dict(st));inn=Counter(g for r in REL.values() for g in r);print('enlaces recibidos por relacionados: min',min(inn[a] for a in arts),'max',max(inn.values()))
for f in list(REL)[:3]+[a for a in arts if 'autonomos-ayudas' in a or 'atto-2-espana' in a]: print(os.path.basename(f)[:50],'->',[os.path.basename(g)[:45] for g in REL[f]])
