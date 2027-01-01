"""Test af skyderen og de tre embed-typer. Kræver Python-pakken playwright og Chrome. Skærmbilleder og testkoder lægges i mappen, der gives som argument."""
import sys, re, pathlib, base64
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent; UD=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/foerefter'); UD.mkdir(exist_ok=True,parents=True)
M='https://tools.roberthendel.dk/SJ/beforeafter/'
fejl=[]
def ok(n,b,x=''):
    print('ok  ' if b else 'FEJL',n,x); b or fejl.append(n)
kerne=lambda f:(R/f).read_text().split('/* KERNE BEGYND')[1].split('/* KERNE SLUT')[0]
ok('samme kerne i begge filer',kerne('index.html')==kerne('embed.html'))
P="e=>parseFloat(e.style.getPropertyValue('--p'))"
with sync_playwright() as pw:
    b=pw.chromium.launch(); billeder={}
    def server(r):
        n=r.request.url.split('#')[0].split('/')[-1]
        if n=='embed.html': r.fulfill(body=(R/n).read_text(),content_type='text/html')
        elif n=='efter.jpg' and 'origin' in r.request.headers: r.abort() # en server, der ikke tillader CORS
        elif n in billeder: r.fulfill(body=billeder[n],content_type='image/jpeg')
        elif n=='vaert': r.fulfill(body='<!doctype html><meta name=viewport content="width=device-width"><body style="margin:0"></body>',content_type='text/html')
        else: r.fulfill(status=404)
    def side(w=1280,h=900,**k):
        c=b.new_context(viewport={'width':w,'height':h},**k); c.route(re.compile('^https:'),server); p=c.new_page(); p.on('pageerror',lambda e:ok('ingen JavaScript-fejl',False,str(e))); p.on('console',lambda m:m.type=='error' and not re.search('404|ERR_FAILED',m.text) and ok('ingen konsolfejl',False,m.text)); return p
    a=side(); a.goto((R/'index.html').as_uri()); a.click('#eks'); a.wait_for_timeout(200); ok('fotokredit nederst på billedet som standard',a.input_value('[data-s=cp]')=='paa' and a.locator('#paper .mk.ne i').count()==2); a.click('[data-r="1"]'); ok('lodret standard er ved siden af mærkaten',a.evaluate("document.querySelector('[data-s=cp]').selectedOptions[0].textContent")=='Ved siden af mærkaten' and a.locator('#paper .mk b+i').count()==2); a.click('[data-r="0"]'); ok('valget overlever et skift af retning',a.input_value('[data-s=cp]')=='paa'); a.screenshot(path=UD/'app.png')
    for k,n in(('b','foer.jpg'),('e','efter.jpg')): billeder[n]=base64.b64decode(a.evaluate(f's.{k}.u').split(',')[1]); (UD/n).write_bytes(billeder[n])
    data=[a.evaluate('kode(0)'),None,a.evaluate('kode(2)')]
    for k,n in(('b','foer.jpg'),('e','efter.jpg')):
        f=a.locator(f'#bil-{k} [type=url]'); f.fill(M+n); a.click(f'#bil-{k} [data-k=hent]'); a.wait_for_function(f"s.{k}.u.startsWith('https')")
    data[1]=a.evaluate('kode(1)'); linket=a.evaluate('kode(0)')
    for i,k in enumerate(data,1): (UD/f'testkode-{i}.txt').write_text(k); ok(f'kode {i} er på én linje','\n' not in k,f'{len(k)//1024} KB')
    # Skyderen i appen
    bx=a.locator('#paper .bx'); hd=a.locator('#paper .hd'); r=bx.bounding_box(); pos=lambda:bx.evaluate(P)
    y=r['y']+r['height']/2; X=lambda q:r['x']+r['width']*q
    a.mouse.click(X(.25),y); ok('klik flytter',abs(pos()-25)<.5,pos())
    a.wait_for_timeout(450); a.mouse.move(X(.25)+8,y); a.mouse.down(); a.mouse.move(X(.7)+8,y,steps=8); ok('træk i håndtag uden hop',abs(pos()-70)<.5,pos())
    a.mouse.move(X(1)+300,y+900,steps=4); ok('træk uden for billedet til 100',pos()==100,pos()); ok('aria følger med',hd.get_attribute('aria-valuenow')=='100'); a.mouse.up()
    a.mouse.move(X(.3),y); ok('slipper',pos()==100)
    hd.focus(); [a.keyboard.press(t) for t in('Home','PageDown','ArrowRight','ArrowLeft','ArrowDown')]; ok('tastatur',pos()==11,pos())
    a.click('[data-r="1"]'); bx.scroll_into_view_if_needed(); hd.focus(); a.keyboard.press('ArrowDown'); ok('tastatur lodret',pos()==51,pos()); a.mouse.click(X(.5),r['y']+r['height']*.2); ok('klik lodret',abs(pos()-20)<.5,pos())
    a.wait_for_timeout(450); a.screenshot(path=UD/'app-lodret.png'); lod=[a.evaluate(f'kode({i})') for i in range(3)]
    a.evaluate("s.t='En meget lang overskrift med <b>kode</b> & \"citat\", som skal fylde flere linjer på en telefon';s.d='Også forklaringen er lang og skal deles over flere linjer på de smalle skærme, så højden bliver prøvet af.';s.kilde='Kilde: En ret lang kilde, der fylder';s.b.c='Foto: Fornavn Mellemnavn Efternavn';s.e.c='Foto: En Helt Anden Fotograf';s.e.l='<img src=x onerror=alert(1)>';s.lod=false;alt()")
    lang=[a.evaluate(f'kode({i})') for i in range(3)]; ok('tekst bliver escapet',a.locator('#paper img').count()==2)
    # Ringen om håndtaget
    sk=lambda f:f.evaluate("getComputedStyle(document.querySelector('.hd svg')).boxShadow"); q=side(); q.goto((R/'index.html').as_uri()); q.click('#eks'); z=q.locator('#paper .bx').bounding_box(); start=sk(q); ok('ingen orange fra start','245, 139, 27' not in start and 'rgb(35, 31, 32) 0px 0px 0px 2px' in start,start)
    q.mouse.click(z['x']+200,z['y']+200); ok('ingen orange efter klik',sk(q)==start); q.keyboard.press('ArrowRight'); ok('tastatur får markering','245, 139, 27' in sk(q)); q.mouse.click(z['x']+300,z['y']+200); ok('markeringen forsvinder ved klik',sk(q)==start)
    q.focus('[data-s=kredit]'); q.evaluate("document.querySelector('#paper .hd').focus()"); ok('fokus fra tastatur får markering','245, 139, 27' in sk(q)); q.evaluate('document.activeElement.blur()')
    q.select_option('[data-s=hr]','#f58b1b'); ok('orange kan vælges','rgb(245, 139, 27) 0px 0px 0px 4px' in sk(q)); q.locator('#paper .bx').screenshot(path=UD/'ring.png'); q.select_option('[data-s=hr]',''); q.locator('#paper .bx').screenshot(path=UD/'kant.png')
    q.select_option('[data-s=hr]','egen'); q.fill('[data-s=he]','#00aa11'); ok('egen farve','rgb(0, 170, 17)' in sk(q)); k0=q.evaluate('kode(0)'); q.evaluate(f"s.b.u='{M}foer.jpg';s.e.u='{M}efter.jpg'"); k1=q.evaluate('kode(1)')
    v=side(); v.goto(M+'vaert'); v.evaluate("k=>document.body.innerHTML=k.join('')",[k0,k1]); v.wait_for_timeout(400); ok('ringen er med i koderne',all('rgb(0, 170, 17)' in sk(f) for f in v.frames[1:])); v.context.close()
    ok('ringfarve renses',q.evaluate("tjek({b:{},e:{},hr:'red;x',he:'url(x)'})").items()>={'hr':'','he':'#f58b1b'}.items() and not q.evaluate("feHtml({...opsaet(),hr:'#fff;x:y'},false).includes('--r:')")); q.context.close()
    plads={}
    for mp,cp in(('top','under'),('top','paa'),('midt','ved'),('midt','paa'),('bund','paa')):
        a.evaluate("([m,c])=>{eksempel();Object.assign(s,{mp:m,cp:c});s.b.c='Foto: Karen Eksempel';s.e.c='Foto: Bo Opdigtet';alt()}",[mp,cp]); plads[mp+'-'+cp]=[a.evaluate(f'kode({i})') for i in(0,2)]
        a.locator('#paper').screenshot(path=UD/f'plads-{mp}-{cp}.png')
    a.evaluate("Object.assign(s,{lod:true,cp:'ved'});alt()"); plads['lodret-ved']=[a.evaluate(f'kode({i})') for i in(0,2)]; a.locator('#paper').screenshot(path=UD/'lodret-ved.png')
    for q in(25,80):
        a.evaluate("v=>styr.saet(v,false)",q); m=a.evaluate("['.f .mk','.e .mk','.bx'].map(x=>{let r=document.querySelector('#paper '+x).getBoundingClientRect();return[r.left+r.width/2,r.top,r.bottom]})"); ok(f'lodret: øverst på førbilledet, nederst på efterbilledet ved {q}',all(abs(v[0]-m[2][0])<1 for v in m) and abs(m[0][1]-m[2][1]-10)<1 and abs(m[2][2]-m[1][2]-10)<1,m)
    a.evaluate("s.lod=false;alt()")
    for k,n in(('b','foer.jpg'),('e','efter.jpg')): a.evaluate(f"s.{k}.u='{M+n}'")
    a.evaluate("Object.assign(s,{mp:'midt',cp:'ved'})"); plads['link']=[a.evaluate('kode(1)')]
    # Alle koder ved alle bredder, indsat som i et CMS
    for navn,K in(('kort',data),('lodret',lod),('lang',lang),*plads.items()):
        for w in(320,375,599,768,1280):
            p=side(w); p.goto(M+'vaert'); p.evaluate("k=>document.body.innerHTML=k.map(x=>'<div class=x style=\"margin-bottom:20px\">'+x+'</div>').join('')",K); p.wait_for_timeout(350)
            for i,f in enumerate([f for f in p.frames if f!=p.main_frame],1):
                m=f.evaluate("()=>{let e=document.querySelector('.fe');return [e.getBoundingClientRect().height,innerHeight,document.documentElement.scrollWidth-innerWidth]}"); luft=m[1]-m[0]
                if not(-1<=luft<=45 and m[2]<=0): ok(f'højde {navn} kode {i} ved {w}',False,m)
            if w in(375,768): p.screenshot(path=UD/f'embed-{navn}-{w}.png',full_page=True)
            p.context.close()
    ok('højder gennemgået',True)
    # Træk i to koder på samme side, og trin uden scripts
    p=side(800,1000); p.goto(M+'vaert'); p.evaluate("k=>document.body.innerHTML=k.join('')",[data[0],data[1],data[2]]); p.wait_for_timeout(400); fr=[f for f in p.frames if f!=p.main_frame]
    for i in(0,1):
        q=fr[i].locator('.bx'); q.scroll_into_view_if_needed(); z=q.bounding_box(); p.mouse.move(z['x']+z['width']/2,z['y']+80); p.mouse.down(); p.mouse.move(z['x']+z['width']*(.2+.5*i),z['y']+80,steps=5); p.mouse.up()
    v=[f.locator('.bx').evaluate(P) for f in fr[:2]]; ok('to skydere hver for sig',abs(v[0]-20)<1 and abs(v[1]-70)<1,v)
    fr[2].locator('label').nth(4).click(); p.wait_for_timeout(450); g=lambda:fr[2].evaluate("getComputedStyle(document.querySelector('.hd')).left"); ok('trin uden scripts',g()=='0px',g()); p.keyboard.press('ArrowLeft'); p.wait_for_timeout(450); ok('trin med piletast',abs(float(g()[:-2])-200)<1,g())
    # Touch: vandret træk flytter, lodret scroller
    p=side(375,700,has_touch=True,is_mobile=True); p.goto(M+'vaert'); p.evaluate("k=>document.body.innerHTML='<div style=height:200px></div>'+k+'<div style=height:1500px></div>'",data[1]); p.wait_for_timeout(400)
    f=p.frames[1]; c=p.context.new_cdp_session(p); z=f.locator('.bx').bounding_box()
    def sv(x0,y0,x1,y1):
        T=lambda t,pt:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':pt}); T('touchStart',[{'x':x0,'y':y0}])
        for i in range(1,11): T('touchMove',[{'x':x0+(x1-x0)*i/10,'y':y0+(y1-y0)*i/10}]); p.wait_for_timeout(16)
        T('touchEnd',[]); p.wait_for_timeout(300)
    ym=z['y']+60; sv(100,ym,300,ym); ok('touch vandret',abs(f.locator('.bx').evaluate(P)-80)<2,f.locator('.bx').evaluate(P))
    sv(100,ym,100,ym-150); ok('touch lodret scroller siden',p.evaluate('scrollY')>80 and abs(f.locator('.bx').evaluate(P)-80)<2,p.evaluate('scrollY'))
    z=f.locator('.bx').bounding_box(); p.touchscreen.tap(60,z['y']+120); ok('tryk flytter',abs(f.locator('.bx').evaluate(P)-16)<1,f.locator('.bx').evaluate(P))
    # embed.html med dårligt input
    for h in('','abc','eyJ2IjoxfQ'): p=side(); p.goto(M+'embed.html#'+h); ok('fejlbesked ved "'+h+'"',p.locator('#besked').count()==1)
    p=side(); p.goto(M+'vaert'); h=p.evaluate("btoa(JSON.stringify({b:{u:'javascript:alert(1)'},e:{u:'https://a.dk/x.jpg'},w:3,h:2,p:50}))"); p.goto(M+'embed.html#'+h); ok('afviser javascript-adresse',p.locator('#besked').count()==1)
    p=side(375,800); p.goto((R/'index.html').as_uri()); p.click('#eks'); ok('app på mobil uden sidescroll',p.evaluate('document.documentElement.scrollWidth')<=375); p.screenshot(path=UD/'app-mobil.png',full_page=True)
    # Fase 2: beskæring, fortryd, gem, projektfiler, PNG og HTML
    c=b.new_context(viewport={'width':1280,'height':1000},accept_downloads=True); c.route(re.compile('^https:'),server); p=c.new_page(); p.on('pageerror',lambda e:ok('ingen JavaScript-fejl',False,str(e)))
    U=(R/'index.html').as_uri(); S=lambda k:p.evaluate('s.'+k); vent=lambda:p.wait_for_timeout(600)
    from PIL import Image, ImageDraw; import io
    def jpg(w,h,venstre,hoejre):
        i=Image.new('RGB',(w,h),venstre); ImageDraw.Draw(i).rectangle([w//2,0,w,h],fill=hoejre); f=io.BytesIO(); i.save(f,'PNG'); return {'name':'x.png','mimeType':'image/png','buffer':f.getvalue()}
    p.goto(U); vent(); ok('tom ved start',p.locator('#tom').count()==1 and p.locator('#undo').is_disabled())
    p.set_input_files('#bil-b [type=file]',jpg(900,600,'red','blue')); p.wait_for_function('!!s.b.u'); p.set_input_files('#bil-e [type=file]',jpg(1600,600,'lime','yellow')); p.wait_for_function('!!s.e.u'); vent()
    ok('advarsel om format',p.locator('#advar').is_visible())
    forhold=lambda:p.evaluate("(()=>{let r=document.querySelector('#paper .e img').getBoundingClientRect();return r.width/r.height})()"); ok('strækkes ikke',abs(forhold()-1600/600)<.01,forhold())
    p.click('#begge'); z=p.locator('#paper .bx').bounding_box(); p.mouse.move(z['x']+300,z['y']+200); p.mouse.down(); p.mouse.move(z['x']+800,z['y']+200,steps=5); p.mouse.up(); ok('træk flytter efterbilledet',S('e.x')==0 and S('b.x')==.5,S('e.x')); ok('advarslen forsvinder',p.locator('#advar').is_hidden())
    p.click('[data-flyt=b]'); p.mouse.move(z['x']+300,z['y']+200); p.mouse.wheel(0,-400); p.wait_for_timeout(100); ok('zoom med musehjul',S('b.z')>1.5,S('b.z')); vent(); ok('strækkes ikke med zoom',abs(forhold()-1600/600)<.01)
    p.click('#begge'); L=p.evaluate("bag(opsaet().e).u"); i=Image.open(io.BytesIO(base64.b64decode(L.split(',')[1]))).convert('RGB'); ok('det fraskårne er væk fra koden',i.size==(900,600) and i.getpixel((700,300))[0]<40 and i.getpixel((860,300))[0]>200,i.size)
    ok('hele billedet er stadig i projektet',S('e.w')==1600)
    # Samme udsnit i appen og i koden
    def farver(loc):
        q=Image.open(io.BytesIO(loc.screenshot())).convert('RGB'); w,h=q.size; return [q.getpixel((int(w*x),h//2+60)) for x in(.1,.3,.6,.85,.95)]
    f1=farver(p.locator('#paper .bx')); p.click('#test'); p.wait_for_timeout(500); f2=farver(p.frame_locator('#paper iframe').locator('.bx')); ok('koden viser samme udsnit',all(abs(x-y)<12 for m,n in zip(f1,f2) for x,y in zip(m,n)),(f1,f2)); p.click('#test')
    # Fortryd og gentag
    p.fill('[data-s=t]','Første'); vent(); p.fill('[data-s=t]','Anden'); p.keyboard.press('Control+z'); ok('fortryd',S('t')=='Første'and p.input_value('[data-s=t]')=='Første',S('t')); p.keyboard.press('Control+Shift+z'); ok('gentag',S('t')=='Anden')
    p.evaluate('styr.saet(20,false)'); p.fill('[data-s=t]','Tredje'); ok('positionen bliver stående, mens man skriver',abs(p.locator('#paper .bx').evaluate(P)-20)<.1)
    p.evaluate("b0=document.querySelector('#paper img')"); p.fill('[data-s=d]','x'); ok('billedet tegnes ikke forfra',p.evaluate("b0===document.querySelector('#paper img')")); vent()
    for fm,v in(('1:1',1),('16:9',16/9),('4:5',.8)): p.select_option('[data-s=fmt]',fm); z=p.locator('#paper .bx').bounding_box(); ok('format '+fm,abs(z['width']/z['height']-v)<.01)
    ok('format i koden','100.000% + ' not in p.evaluate('kode(0)') and '125.000% + ' in p.evaluate('kode(0)'))
    vent(); ok('viser at det er gemt',p.inner_text('#status')=='Gemt i denne browser',p.inner_text('#status')); før=p.evaluate('JSON.stringify(s)'); p.reload(); p.wait_for_function('!!s.b.u'); ok('arbejdet kommer igen',p.evaluate('JSON.stringify(s)')==før)
    def hentet(k):
        with p.expect_download() as d: p.click(k)
        f=UD/('hentet'+pathlib.Path(d.value.suggested_filename).suffix); d.value.save_as(f); return f
    f=hentet('#gem'); p.once('dialog',lambda d:d.accept()); p.click('#reset'); vent(); ok('ny skyder rydder alt',p.evaluate("s.b.u===''&&hist.length===1") and p.evaluate("db(o=>o.get('seneste'))") is None)
    p.reload(); vent(); ok('intet kommer igen efter ny skyder',p.evaluate('tom()')); p.set_input_files('#projekt',str(f)); p.wait_for_function('!!s.b.u'); ok('projekt åbner ens',p.evaluate('JSON.stringify(s)')==før)
    for navn,ind in(('skrald','{'),('fremmed','{"app":"andet"}')): p.set_input_files('#projekt',{'name':'a.json','mimeType':'application/json','buffer':ind.encode()}); p.wait_for_timeout(100); ok('afviser '+navn,'kan ikke åbnes' in p.inner_text('#msg') and p.evaluate('JSON.stringify(s)')==før)
    o=p.evaluate("""tjek({b:{u:'javascript:alert(1)',z:99},e:{u:'data:text/html;base64,AAAA'},bg:'red;}',mp:'x',p:-4})"""); ok('projektfil renses',o['b']['u']=='' and o['e']['u']=='' and o['b']['z']==1 and o['bg']=='#fcf9f4' and o['mp']=='top' and o['p']==50)
    # PNG og HTML
    p.evaluate("s.t='En lang overskrift, der skal deles over to linjer i billedet, så det kan ses';s.fmt='b';s.b.l='Før';s.e.l='Efter';s.e.c='Foto: Bo Opdigtet';s.cp='paa';alt();styr.saet(30,false)"); i=Image.open(hentet('#png')).convert('RGB'); ok('PNG er 1.600 pixel bred',i.size[0]==1600,i.size); y=i.size[1]-500; ok('PNG viser positionen',i.getpixel((300,y))[2]+i.getpixel((300,y))[0]>200 and i.getpixel((300,y))[1]<60 and i.getpixel((700,y))[1]>200,(i.getpixel((300,y)),i.getpixel((700,y))))
    p.evaluate("s.lod=true;alt()"); hentet('#png').rename(UD/'png-lodret.png'); p.evaluate("s.lod=false;alt();styr.saet(30,false)"); hentet('#png')
    h=hentet('#html'); q=c.new_page(); q.goto(h.as_uri()); q.locator('.bx').click(position={'x':100,'y':200}); ok('gemt HTML virker',abs(q.locator('.bx').evaluate(P)-10)<1,q.locator('.bx').evaluate(P))
    # Links
    D=lambda u:p.evaluate('u=>direkte(new URL(u))',u)
    ok('Dropbox',D('https://www.dropbox.com/scl/fi/ab/x.jpg?rlkey=k1&dl=0')['u']=='https://www.dropbox.com/scl/fi/ab/x.jpg?rlkey=k1&raw=1'); ok('Google Drive',all('id=AB_c-1&' in D(u)['u'] for u in('https://drive.google.com/file/d/AB_c-1/view?usp=sharing','https://drive.google.com/open?id=AB_c-1')))
    ok('Flickr-side og privat Dropbox',all('fejl' in D(u) for u in('https://www.flickr.com/photos/a/1','https://flic.kr/p/a','https://www.dropbox.com/home/x.jpg')) and 'fejl' not in D('https://live.staticflickr.com/1/2.jpg'))
    # Linket billede med udsnit gennem embed.html, og PNG når serveren ikke tillader det
    for k,n in(('b','foer.jpg'),('e','efter.jpg')): f=p.locator(f'#bil-{k} [type=url]'); f.fill(M+n); p.click(f'#bil-{k} [data-k=hent]'); p.wait_for_function(f"s.{k}.u.startsWith('https')")
    p.evaluate("s.e.z=2;s.e.x=1;s.e.y=0;alt()"); stil=p.evaluate("document.querySelector('#paper .e img').style.cssText"); q=c.new_page(); q.goto(M+'vaert'); q.evaluate("k=>document.body.innerHTML=k",p.evaluate('kode(1)')); q.wait_for_timeout(400); ok('udsnit i embed.html',q.frames[1].evaluate("document.querySelector('.e img').style.cssText")==stil,stil)
    ok('CORS opdages',p.evaluate('[s.b.u,s.e.u].map(u=>IMG.get(u).cors)')==[True,False]); p.click('#png'); p.wait_for_timeout(300); ok('PNG uden adgang giver besked','lader ikke appen' in p.inner_text('#msg'))
    # GIF
    p.click('[data-m="1"]'); p.wait_for_timeout(1200); ok('GIF uden adgang giver besked','ikke laves en GIF' in p.inner_text('#msg'),p.inner_text('#msg'))
    from PIL import ImageSequence
    import random; random.seed(1)
    def foto(w,h,c):
        i=Image.effect_noise((w//3,h//3),60).resize((w,h),Image.BICUBIC).convert('RGB'); i=Image.blend(i,Image.new('RGB',(w,h),c),.5); f=io.BytesIO(); i.save(f,'PNG'); return {'name':'x.png','mimeType':'image/png','buffer':f.getvalue()}
    p.once('dialog',lambda d:d.accept()); p.click('#reset'); p.click('[data-m="1"]')
    p.set_input_files('#bil-b [type=file]',foto(1500,1000,(200,60,40))); p.wait_for_function('!!s.b.u'); p.set_input_files('#bil-e [type=file]',foto(1500,1000,(40,80,200))); p.wait_for_function('!!s.e.u')
    def gif(navn):
        p.wait_for_function('gif&&gif.nø===gifNøgle()&&!arbejder'); f=hentet('#export'); i=Image.open(f); L=[]; T=[]
        for q in ImageSequence.Iterator(i): L.append(q.convert('RGB').copy()); T.append(q.info['duration'])
        f.rename(UD/f'{navn}.gif'); return i,L,T,(UD/f'{navn}.gif').stat().st_size
    snit=lambda i,k:tuple(round(x) for x in i.crop(k).resize((1,1),Image.BOX).getpixel((0,0)))
    i,L,T,n=gif('gif-foto'); ok('GIF: mål, løkke og varighed',i.size[0]==640 and i.info.get('loop')==0 and len(L)==36 and abs(sum(T)-2490)<60,(i.size,len(L),sum(T),f'{n//1024} KB'))
    ok('GIF: før, midt og efter',all((lambda a,b:(a[0]>a[2])==x and (b[0]>b[2])==y)(snit(L[j],(20,100,120,300)),snit(L[j],(500,100,620,300))) for j,x,y in((0,True,True),(9,True,False),(18,False,False),(27,True,False))))
    k=(0,0,640,i.size[1]); D2=p.evaluate("(async()=>{let d=await gifData();let m=a=>{let t=[0,0,0];for(let i=0;i<a.length;i+=4)for(let c=0;c<3;c++)t[c]+=a[i+c];return t.map(x=>x*4/a.length)};return[m(d.f),m(d.e)]})()"); ok('GIF: farverne holder',all(abs(a-b)<4 for j,v in((0,D2[0]),(18,D2[1])) for a,b in zip(snit(L[j],k),v)),(snit(L[0],k),D2[0]))
    p.evaluate("s.gs=.5;s.gp=2;s.gt=true;s.t='Overskrift';s.fmt='4:5';s.lod=true;s.b.l='Før';s.e.l='Efter';alt()"); p.wait_for_timeout(50); p.evaluate("s.gp=1;alt()"); i,L,T,n=gif('gif-hoej'); ok('GIF: høj, lodret, ny fart',i.size[0]==512 and i.size[1]>640 and len(L)==18 and abs(sum(T)-2890)<40,(i.size,len(L),sum(T)))
    p.evaluate("s.lod=false;s.fmt='b';alt()"); gif('gif-x'); vent(); p.reload(); p.wait_for_function('!!s.b.u&&!!gif'); ok('GIF kommer igen',p.locator('#gifbillede').count()==1)
    p.click('#begge'); ok('oven på hinanden i GIF',p.locator('#paper .begge').count()==1); p.click('#begge'); p.click('[data-m="0"]'); ok('tilbage til interaktiv',p.locator('#paper .hd').count()==1 and p.inner_text('#export')=='Kopiér embed-kode' and p.locator('#export').is_enabled() and S('t')=='Overskrift')
    p.wait_for_timeout(900); ok('ingen GIF dukker op bagefter',p.locator('#gifbillede').count()==0)
    p.set_viewport_size({'width':375,'height':800}); ok('fase 2 på mobil uden sidescroll',p.evaluate('document.documentElement.scrollWidth')<=375)
    a.evaluate("eksempel()") ; a.click('#export'); a.screenshot(path=UD/'dialog.png')
    b.close()
print('\n'+('FEJL: '+', '.join(fejl) if fejl else 'Alt bestået')); sys.exit(bool(fejl))
