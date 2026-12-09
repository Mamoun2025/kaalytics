"""Audit de netteté (Mamoun, 09/12/2026 : « HD partout, Ultra HD même ») : pour chaque image ou vidéo de plus de 120 px,
facteur = pixels d'écran à remplir / pixels du fichier réellement chargé (densité de l'écran comprise).
Au-dessus de 1 : le navigateur agrandit, l'image est floue. Écrans : ordinateur 1920 à 150 % (portable Windows courant),
téléphone 390 en densité 3. Les images à plusieurs tailles (srcset) sont mesurées sur le fichier choisi.
Usage : lourd python3 scripts/design/nettete.py DOSSIER [page ...]   (sans page : tout le site)"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, "."); from scripts.design.serveur_local import demarrer
from scripts.design.tour import pages_du_site
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
_, BASE = demarrer(Path("."))
JS = r"""async () => {
 const vw=innerWidth, vh=innerHeight, res=[];
 const urls=(bg)=>[...bg.matchAll(/url\("?([^")]+)"?\)/g)].map(m=>m[1]);
 const couches=(bg)=>{const out=[];let d=0,cur='';for(const ch of bg){if(ch==='(')d++;if(ch===')')d--;if(ch===','&&d===0){out.push(cur.trim());cur='';}else cur+=ch;}out.push(cur.trim());return out;};
 const tailles=(bs)=>{const out=[];let d=0,cur='';for(const ch of bs){if(ch==='(')d++;if(ch===')')d--;if(ch===','&&d===0){out.push(cur.trim());cur='';}else cur+=ch;}out.push(cur.trim());return out;};
 const nat={};
 const charger=(u)=>nat[u]||(nat[u]=new Promise(r=>{const i=new Image();i.onload=()=>r([i.naturalWidth,i.naturalHeight]);i.onerror=()=>r(null);i.src=u;}));
 const echelle=(bs,W,H,nw,nh)=>{ if(bs==='cover')return Math.max(W/nw,H/nh); if(bs==='contain')return Math.min(W/nw,H/nh);
   const [a,b]=bs.split(' '); const v=(x,ref,n)=>x==null||x==='auto'?null:x.endsWith('%')?ref*parseFloat(x)/100/n:x.endsWith('px')?parseFloat(x)/n:null;
   const sx=v(a,W,nw), sy=v(b,H,nh); return sx??sy??1; };
 const els=[...document.querySelectorAll('*')];
 for(const el of els){ const r=el.getBoundingClientRect();
   for(const pseudo of [null,'::before','::after']){ const s=getComputedStyle(el,pseudo); if(!s.backgroundImage||s.backgroundImage==='none'||!s.backgroundImage.includes('url('))continue;
     if(pseudo&&s.content==='none')continue;
     let W=r.width,H=Math.max(r.height,1); if(pseudo&&s.position==='fixed'){W=vw;H=vh;}
     if(W<40||H<40)continue;
     const L=couches(s.backgroundImage), T=tailles(s.backgroundSize);
     for(let k=0;k<L.length;k++){ const u=urls(L[k])[0]; if(!u||u.startsWith('data:'))continue; const n=await charger(u); if(!n||!n[0])continue;
       res.push({type:'fond',url:u,el:(el.className&&el.className.baseVal===undefined?String(el.className):el.tagName).slice(0,60)+(pseudo||''),W:Math.round(W),H:Math.round(H),nw:n[0],nh:n[1],f:+(echelle(T[k]||T[0]||'auto',W,H,n[0],n[1])*devicePixelRatio).toFixed(2)}); } } }
 for(const img of document.images){ const r=img.getBoundingClientRect(); if(r.width<120||!img.naturalWidth)continue; const fit=getComputedStyle(img).objectFit;
   const vrai=await charger(img.currentSrc||img.src); const nw=vrai?vrai[0]:img.naturalWidth, nh=vrai?vrai[1]:img.naturalHeight;
   const f=(fit==='cover'?Math.max(r.width/nw,r.height/nh):fit==='contain'?Math.min(r.width/nw,r.height/nh):r.width/nw)*devicePixelRatio;
   res.push({type:'img',url:img.currentSrc||img.src,el:String(img.className).slice(0,60),W:Math.round(r.width),H:Math.round(r.height),nw:nw,nh:nh,f:+f.toFixed(2)}); }
 for(const v of document.querySelectorAll('video')){ const r=v.getBoundingClientRect(); if(r.width<120||!v.videoWidth)continue; const fit=getComputedStyle(v).objectFit;
   const f=(fit==='cover'?Math.max(r.width/v.videoWidth,r.height/v.videoHeight):r.width/v.videoWidth)*devicePixelRatio;
   res.push({type:'video',url:v.currentSrc,el:String(v.className).slice(0,60),W:Math.round(r.width),H:Math.round(r.height),nw:v.videoWidth,nh:v.videoHeight,f:+f.toFixed(2)}); }
 return res; }"""
ECRANS = {"ordinateur": dict(viewport={'width':1920,'height':1080}, device_scale_factor=1.5),
          "telephone": dict(viewport={'width':390,'height':844}, device_scale_factor=3, is_mobile=True, has_touch=True)}
CHOIX = sys.argv[2:]
tout = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for nom, opts in ECRANS.items():
        c = b.new_context(**opts); pg = c.new_page()
        for page in (CHOIX or pages_du_site()):
            chemin = "/" + page.removesuffix(".html").removesuffix("index").rstrip("/")
            try:
                pg.goto(BASE + (chemin or "/"), wait_until="load", timeout=30000)
                h = pg.evaluate("document.documentElement.scrollHeight")
                for y in range(0, h, 900): pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(60)
                pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(700)
                for x in pg.evaluate(JS): x.update(page=page, ecran=nom); tout.append(x)
            except Exception as e:
                print("échec", nom, page, str(e)[:80])
        c.close()
    b.close()
json.dump(tout, open(OUT / "audit.json", "w"), indent=0, ensure_ascii=False)
print(len(tout), "mesures")
