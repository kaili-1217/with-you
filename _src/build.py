"""由首頁 index.html（夕陽版）產生其他款式的網站。
首頁是唯一的底稿：表單、靈感、條款、動畫都改首頁，再執行 python3 _src/build.py。
需要 playwright（產生存圖用的 main.png）與 segno（QR code）。"""
import re,json,os,sys,base64
import segno
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SITE='https://kaili-1217.github.io/with-you/'
base=open(R+'/index.html').read()
def tk(n):return open(f'{R}/_src/tickets/{n}.html').read()
def svgs(n):return re.findall(r'<svg.*?</svg>',tk(n),re.S)
def clean(s):return re.sub(r' style="[^"]*"','',s,count=1)
INFO='<dl class="info"><div><dt>車次</dt><dd>陪你號</dd></div><div><dt>車廂</dt><dd>同一節</dd></div><div><dt>座位</dt><dd>你旁邊</dd></div></dl>'
ROUTE='<div class="route"><p><strong>想做</strong>一直以來<small>出發</small></p><i aria-hidden="true"></i><p><strong>做到</strong>你說的那天<small>抵達</small></p></div>'
TRAINCSS='''.route{display:flex;justify-content:center;gap:16px;text-align:center;flex:1 1 250px}.route p{font-weight:700;margin:0}.route strong{display:block;font-size:clamp(46px,7vw,58px);font-weight:900;line-height:1.2}.route small{display:block;font-weight:400;font-size:14px}.route i{flex:none;width:0;height:0;border:14px solid transparent;border-left:24px solid var(--go);border-right:0;margin-top:22px}
.info{flex:1 1 170px;margin:0}.info div{display:flex;gap:14px;align-items:baseline;border-bottom:2px solid var(--line);padding:5px 0}.info dt{font-size:14px}.info dd{margin:0;font-size:22px;font-weight:900}
.up{display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;padding:22px 24px}'''
GRID='''.cells{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0 0;padding-top:12px}.cells dt{font-size:14px}.cells dd{margin:0;font-size:22px;font-weight:900;line-height:1.35}@media(max-width:480px){.cells{grid-template-columns:repeat(2,minmax(0,1fr))}}'''
def cells(L):return '<dl class="cells">'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in L)+'</dl>'
T={
'cinema':dict(src='Cinema',title='電影票',vars='--red:#181410;--deep:#4d3d10;--blue:#b3241c;--sun:#ffc629;--paper:#fffdf6;--ink:#181410;--on:#fff;--label:#181410',
  hi='燈光暗下來，下一場的主角是你。',stub=('主演','票號','片名'),when='場次',pad='驗票處',go='訂下這一場',done='訂好了，還差最後一步',form='寫下這部片要演什麼',
  css='.main{background:#ffc629}.strip{height:30px;background:#181410 radial-gradient(circle,transparent 0 0)}.strip::before{content:"";display:block;height:100%;background:repeating-linear-gradient(90deg,transparent 0 11px,#fff 11px 29px,transparent 29px 40px) 0 50%/100% 13px no-repeat}.words{padding:18px 24px}.words h1{font-size:clamp(42px,8.6vw,66px);line-height:1.1}.main{display:flex;flex-direction:column}.main .words{flex:1;display:flex;flex-direction:column}.cells{margin-top:auto!important}.words h1{padding-bottom:14px}.words p{margin:0 0 8px;font-weight:700}.cells{border-top:4px solid #181410;margin-top:14px}'+GRID,
  main='<div class="strip"></div><div class="words"><p>真人真事，我陪你演完</p><h1>你一直想做的<br>那件事</h1>'+cells([('主演','你'),('友情客串','我'),('片長','做完為止'),('劇本','你決定')])+'</div><div class="strip"></div>',
  hide='h1',slot=dict(x=43,y=98,w=684,h=198,max=84,color='#181410',label='',mid=1),side=dict(bg='#ffffff',line='#181410',label='#181410',ink='#181410',stamp='#b3241c')),
'boarding':dict(src='Boarding',title='登機證',vars='--red:#0f2a5c;--deep:#071737;--blue:#1f5fd0;--sun:#ffa45c;--paper:#fff;--ink:#0f2a5c;--on:#fff;--label:#1f5fd0',
  hi='各位旅客您好，本航班即將啟程，請繫妥您的安全帶。',stub=('PASSENGER','FLIGHT NO.','DESTINATION'),when='DATE',pad='CHECK-IN',go='完成報到',done='報到完成，還差最後一步',form='填寫你的目的地',
  css='.stub{background:#eaf2ff}.main{display:flex;flex-direction:column}.main .words{flex:1;display:flex;flex-direction:column;justify-content:space-between}.bar{background:#1f5fd0;color:#fff;padding:12px 24px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0 16px;font-weight:900;font-size:19px}.bar small{font-size:15px;font-weight:700;align-self:center}.fly{display:flex;align-items:center;justify-content:space-between;gap:10px}.fly p{flex:none;margin:0;font-size:14px}.fly strong{display:block;font-size:clamp(23px,6vw,46px);font-weight:900;line-height:1.2;white-space:nowrap}.main .fly svg{flex:0 1 150px;width:0;min-width:40px}.words h1{font-size:clamp(21px,3.4vw,27px);margin-top:16px}.cells{border-top:2px solid #1f5fd0;margin-top:14px}'+GRID,
  main=lambda:'<div class="bar"><span>WITH YOU AIRLINES</span><small>BOARDING PASS　SEAT CONFIRMED</small></div><div class="words"><div class="fly"><p>DEPARTURE<strong>SOFA</strong>沙發</p>'+clean(svgs('Boarding')[0])+'<p>ARRIVAL<strong>ANYWHERE</strong>任何地方</p></div><h1>你一直想做的那件事，我陪你。</h1>'+cells([('TRAVEL WITH','我'),('SEAT','你旁邊'),('BOARDING TIME','你說了算'),('BAGGAGE','好心情')])+'</div>',
  hide='h1',slot=dict(x=43,y=222,w=684,h=100,max=42,color='#0f2a5c',label='DESTINATION',lc='#1f5fd0'),side=dict(bg='#eaf2ff',line='#1f5fd0',label='#1f5fd0',ink='#0f2a5c',stamp='#1f5fd0')),
'train':dict(src='TrainNew',title='火車票',vars='--red:#2b1a3a;--deep:#130a1b;--blue:#cf4310;--sun:#ffb21a;--paper:#fff;--ink:#2b1a3a;--on:#fff;--label:#b83a0c;--go:#cf4310;--line:#f3b79d',
  hi='各位旅客，開往「做到」的列車即將進站。',stub=('乘客','票號','想做的事'),when='發車時間',pad='剪票處',go='剪票上車',done='剪好了，還差最後一步',form='寫下你想做的那件事',
  css=TRAINCSS+'.main{display:flex;flex-direction:column}.low{flex:1;display:flex;flex-direction:column;justify-content:space-between;background:#cf4310;color:#fff;padding-top:16px}.low h1{font-size:clamp(22px,4.4vw,31px);padding:0 24px;margin-bottom:-8px}.low svg{margin-top:0}',
  main=lambda:'<div class="up">'+ROUTE+INFO+'</div><div class="low"><h1>你一直想做的那件事，我陪你。</h1>'+clean([x for x in svgs('TrainNew') if '180' in x and 'viewBox="0 0 764 180"' in x][0]).replace('viewBox="0 0 764 180"','viewBox="0 62 764 116"')+'</div>',
  hide='div[style*="flex-grow: 1; position: relative"] > p',slot=dict(x=39,y=278,w=690,h=62,max=38,color='#ffffff',label='',mid=1),side=dict(bg='#ffffff',line='#cf4310',label='#cf4310',ink='#2b1a3a',stamp='#cf4310',foot='#cf4310')),
'train-view':dict(src='TrainView',title='火車票',vars='--red:#0e3338;--deep:#061a1d;--blue:#0b6b6b;--sun:#ffd34d;--paper:#fff;--ink:#0e3338;--on:#fff;--label:#0b6b6b;--go:#ef6a3a;--line:#9fd4d2',
  hi='各位旅客，開往「做到」的列車即將進站。',stub=('乘客','票號','想做的事'),when='發車時間',pad='剪票處',go='剪票上車',done='剪好了，還差最後一步',form='寫下你想做的那件事',
  css=TRAINCSS+'.low{background:#0b6b6b;color:#fff;padding:12px 24px}.low h1{font-size:clamp(20px,3.4vw,25px)}',
  main=lambda:clean(svgs('TrainView')[0])+'<div class="up">'+ROUTE+INFO+'</div><div class="low"><h1>你一直想做的那件事，我陪你。</h1></div>',
  hide='div[style*="height: 50px"][style*="background: #0b6b6b"] > span',slot=dict(x=32,y=399,w=700,h=44,max=30,color='#ffffff',label='',mid=1),side=dict(bg='#ffffff',line='#0b6b6b',label='#0b6b6b',ink='#0e3338',stamp='#0b6b6b')),
'type':dict(src='Type',title='大字版',vars='--red:#ffb3c7;--deep:#e487a1;--blue:#2746c9;--sun:#ffb3c7;--paper:#fff;--ink:#17256b;--on:#17256b;--label:#2746c9',
  hi='你拿到的不是票，是一個會準時出現的人。',stub=('持有人','編號','想做的事'),when='時間',pad='蓋章處',go='蓋章兌換',done='蓋好了，還差最後一步',form='寫下你想做的那件事',
  css='.main{background:#2746c9;color:#fff;container-type:inline-size}.big{display:flex;align-items:center;overflow:hidden}.big span{flex:none;font-size:62cqw;line-height:1;margin:-3cqw 0 0 -5cqw;font-weight:900;color:#ffb3c7}.big h1{font-size:7cqw;line-height:1.3;margin-left:3cqw}.words{padding:0 24px 22px}.words p{margin:0}',
  main='<div class="big"><span aria-hidden="true">陪</span><h1>你一直<br>想做的<br>那件事，<br>我陪你。</h1></div><div class="words"><p>憑券兌換我一次。做什麼，你決定。</p></div>',
  hide='div[style*="left: 474px"]',slot=dict(x=477,y=44,w=262,h=370,max=54,color='#ffffff',label='想做的事',lc='#ffb3c7'),side=dict(bg='#ffffff',line='#2746c9',label='#2746c9',ink='#17256b',stamp='#2746c9')),
}
DRAW=r'''async function draw(day){
  // 橫式票券：左側主券為預先產生的 main.png，願望與副券在這裡寫上去
  const C=__CFG__,S=2,M=30,W=1080,H=450,TX=767,sans='"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif',hand='"LXGW WenKai TC",'+sans;
  const one=i=>val(i).replace(/\s+/g," "),wish=one("f-wish"),why=one("f-why"),foot=why?74:M;
  const rows=[[C.names[0],one("f-name")],[C.names[1],one("f-no")],[C.when,val("f-when")]].filter(r=>r[1]),all=wish+why+day+rows.flat().join("");
  const im=new Image();im.src="main.png";
  await Promise.all([im.decode(),wait(Promise.all([document.fonts.load('700 30px "LXGW WenKai TC"',all),document.fonts.load('900 40px "Noto Sans TC"',"已兌換說好了，你要陪我。"+all),document.fonts.load('700 18px "Noto Sans TC"',"一直沒做是因為："+all)]).catch(()=>{}),2500)]);
  const css=getComputedStyle(document.documentElement),v=n=>css.getPropertyValue(n).trim(),c=document.createElement("canvas"),x=c.getContext("2d");
  c.width=(W+2*M)*S;c.height=(H+M+foot)*S;x.scale(S,S);x.fillStyle=v("--red");x.fillRect(0,0,W+2*M,H+M+foot);x.translate(M,M);
  const wrap=(t,w)=>{const o=[];let l="";for(const ch of t){if(l&&x.measureText(l+ch).width>w&&!"，。、！？".includes(ch)){o.push(l);l=""}l+=ch}return o.push(l),o};
  const fit=(t,f,max,min,w,h,lh)=>{for(let z=max;;z--){x.font=f[0]+" "+z+"px "+f[1];const ls=wrap(t,w);if(z<=min||ls.length*z*lh<=h)return[z,ls]}};
  x.drawImage(im,0,0,TX,H);
  const s=C.slot;let y0=s.y,h0=s.h;
  if(s.label){x.fillStyle=s.lc;x.font="700 20px "+sans;x.fillText(s.label,s.x,y0+20);y0+=30;h0-=30}
  const[z,ls]=fit(wish,["900",sans],s.max,12,s.w,h0,1.2);x.fillStyle=s.color;
  const y1=s.mid?y0+(h0-ls.length*z*1.2)/2:y0;ls.forEach((l,i)=>x.fillText(l,s.x,y1+z*(1.0+i*1.2)));
  const d=C.side;x.fillStyle=d.bg;x.fillRect(TX,0,W-TX,H);if(d.foot){x.fillStyle=d.foot;x.fillRect(TX,267,W-TX,H-267)}
  x.strokeStyle=d.line;x.lineWidth=3;x.strokeRect(1.5,1.5,W-3,H-3);
  x.lineWidth=4;x.setLineDash([12,9]);x.beginPath();x.moveTo(TX,0);x.lineTo(TX,d.foot?267:H);x.stroke();if(d.foot){x.strokeStyle="#fff";x.beginPath();x.moveTo(TX,267);x.lineTo(TX,H);x.stroke()}x.setLineDash([]);
  const l=TX+28,r=W-28;let y=14;
  for(const[k,t]of rows){
    x.fillStyle=d.label;x.font="700 18px "+sans;x.fillText(k,l,y+20);
    let n=30;do x.font="700 "+n+"px "+hand;while(x.measureText(t).width>r-l&&--n>12);
    x.fillStyle=d.ink;x.fillText(t,l,y+54);x.fillRect(l,y+65,r-l,2);y+=80;
  }
  x.fillStyle=d.foot?"#fff":d.stamp;x.font="700 20px "+sans;x.fillText("說好了，",l,386);x.fillText("你要陪我。",l,414);
  x.save();x.translate(r-70,356);if(d.foot){x.fillStyle="#fff";x.beginPath();x.arc(0,0,78,0,7);x.fill()}x.rotate(-.24);x.strokeStyle=x.fillStyle=d.stamp;x.textAlign="center";
  x.lineWidth=5;x.beginPath();x.arc(0,0,68,0,7);x.stroke();x.lineWidth=2.5;x.beginPath();x.arc(0,0,60,0,7);x.stroke();
  x.font="900 30px "+sans;x.fillText("已兌換",0,4);x.font="700 18px "+sans;x.fillText(day,0,30);x.restore();
  if(why){const[k,ws]=fit("一直沒做是因為："+why,["700",sans],20,14,W-20,48,1.35);x.fillStyle=v("--on");ws.forEach((t,i)=>x.fillText(t,4,H+30+i*k*1.35))}
  return c.toDataURL("image/png");
}
'''
def build(k,t):
    s=base
    def r(a,b):
        nonlocal s
        assert s.count(a)==1,(k,s.count(a),a);s=s.replace(a,b)
    def cut(a,b,new):
        nonlocal s
        i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
    cut(':root{','\n',':root{color-scheme:light;'+t['vars']+'}')
    r('<title>陪你一件事兌換券</title>',f'<title>陪你一件事 {t["title"]}</title>')
    r('<div id="dim"></div>','<style>\n'+t['css']+'\n</style>\n<div id="dim"></div>')
    r('嗨，你拿到了一張很少發出去的券。',t['hi'])
    m=t['main']() if callable(t['main']) else t['main']
    cut('<div class="main">','<div class="stub" id="stub">','<div class="main">'+m+'</div>\n    ')
    for a,b in zip(('持有人','編號','想做的事'),t['stub']):r(f'<b>{a}</b>',f'<b>{b}</b>')
    r('<div class="pad">蓋章處',f'<div class="pad">{t["pad"]}');r('height="18" rx="4" fill="#1c4a96"/>','height="18" rx="4" style="fill:var(--blue)"/>')
    r('<button class="go">蓋章兌換</button>',f'<button class="go">{t["go"]}</button>')
    r('<h2>蓋好了，還差最後一步</h2>',f'<h2>{t["done"]}</h2>');r('<h2>寫下你想做的那件事</h2>',f'<h2>{t["form"]}</h2>')
    cfg=json.dumps(dict(names=t['stub'][:2],when=t['when'],slot=t['slot'],side=t['side']),ensure_ascii=False)
    cut('async function draw(day){','const show=()=>',DRAW.replace('__CFG__',cfg))
    os.makedirs(f'{R}/{k}',exist_ok=True);open(f'{R}/{k}/index.html','w').write(s)
def qrsvg(url):
    m=[list(r) for r in segno.make(url,error='m').matrix];n=len(m)
    d=''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if m[y][x])
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {n+6} {n+6}" width="390" height="390" shape-rendering="crispEdges"><rect x="-3" y="-3" width="{n+6}" height="{n+6}" fill="#fff"/><path fill="#111" d="{d}"/></svg>'
for k,t in T.items():build(k,t)
# 夕陽版與首頁相同，另外放一份在 sunset/
os.makedirs(R+'/sunset',exist_ok=True);open(R+'/sunset/index.html','w').write(base)
os.makedirs(R+'/_src/qr',exist_ok=True);open(R+'/_src/qr/sunset.svg','w').write(qrsvg(SITE+'sunset/'))
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':450},device_scale_factor=2)
    for k,t in T.items():
        q=qrsvg(SITE+k+'/');os.makedirs(R+'/_src/qr',exist_ok=True);open(f'{R}/_src/qr/{k}.svg','w').write(q)
        h=re.search(r'</helmet>(.*?)</x-dc>',tk(t['src']),re.S)[1]
        h=re.sub(r'/_blob/\w+','data:image/svg+xml;base64,'+base64.b64encode(q.encode()).decode(),h).replace("'Noto Sans TC'","'Noto Sans TC','Noto Sans CJK TC'")
        g.set_content('<html lang="zh-Hant"><meta charset="utf-8"><style>body{margin:0}'+t['hide']+'{visibility:hidden}</style>'+h);g.wait_for_timeout(300)
        g.screenshot(path=f'{R}/{k}/main.png',clip=dict(x=0,y=0,width=767,height=450))
