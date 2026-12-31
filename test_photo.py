# فحص الصورة الشخصية (صفحة الطاقم + النظام) ببيانات وهمية: TQ=… SYS=… python3 test_photo.py
import os,asyncio,json,base64
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
exec(open('test_screens.py').read().split('async def go():')[0])
from playwright.async_api import async_playwright
TQP='file://'+os.path.abspath(os.environ.get('TQ','taqm/index.html'))
ok=True
def t(n,c,x=''):
  global ok; ok=ok and bool(c); print(('✅ ' if c else '❌ ')+n,x)
TM="""localStorage.setItem('tqm','TOK');window.__c=[];window.__p={live:'',pending:''};window.__off=false;window.__mock=(fn,a)=>new Promise(r=>setTimeout(()=>{__c.push([fn,a]);
 if(fn==='staffGet')return r({ok:true,data:{me:{name:'سامر مثال',type:'مرافق'},office:'0789188998',today:'2026-12-31',cases:[]}});
 if(fn==='staffPhoto'){if(__off)return r({ok:false,error:'طلب غير معروف'});if(a[1]==='get')return r({ok:true,data:__p});if(a[1]==='set'){__p.pending=a[2].img;return r({ok:true,data:true})}__p={live:'',pending:''};return r({ok:true,data:true})}
 r({ok:true})},30))"""
GS=dict(s=dict(id='s1',name='سامر مثال',type='مرافق',area='عمان',phone='0791111111',active='نعم'),cases=[],payouts=[],repl=[])
M=M.replace('const D=','const D=Object.assign({getStaff:%s},'%json.dumps(GS,ensure_ascii=False),1).replace(',C=','),C=',1)
SM2="""window.__ph=[];window.__P={live:'',pending:IMG};const _iv=setInterval(()=>{if(window.google&&google.script&&google.script.run&&!google.script.run.photoAdmin){const R=google.script.run;let g0;const ws=R.withSuccessHandler;R.withSuccessHandler=function(f){g0=f;return ws.call(this,f)};
 R.marketAdmin=function(){const g=g0;setTimeout(()=>g({ok:true,data:{show:{s1:true},requests:[]}}),20)};
 R.photoAdmin=function(t,a,p){__ph.push([a,p]);const g=g0;setTimeout(()=>{if(a==='list')return g({ok:true,data:__P.pending?[{id:'s1',name:'سامر مثال'}]:[]});if(a==='get')return g({ok:true,data:Object.assign({},__P)});if(a==='ok')__P={live:__P.pending,pending:''};if(a==='no')__P.pending='';if(a==='del')__P={live:'',pending:''};g({ok:true,data:true})},20)};clearInterval(_iv)}},1)"""
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");E=[];SH=os.environ.get('SHOT','/tmp')
    x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.add_init_script(TM);await g.goto(TQP);await g.wait_for_timeout(300);await g.click('#menu');await g.wait_for_selector('#php')
    big=await g.evaluate("""()=>{const c=document.createElement('canvas');c.width=1500;c.height=2000;const k=c.getContext('2d');k.fillStyle='#88aacc';k.fillRect(0,0,1500,2000);for(let i=0;i<40000;i++){k.fillStyle='rgb('+(i*7%255)+','+(i*13%255)+','+(i*29%255)+')';k.fillRect(i*37%1500,i*91%2000,9,9)}return c.toDataURL('image/jpeg',.95).split(',')[1]}""")
    f=lambda n,m,d:[{'name':n,'mimeType':m,'buffer':d}]
    await g.set_input_files('#phf',f('x.jpg','image/jpeg',b'not an image'));await g.wait_for_selector('#phe .err');t('ملف خربان: رسالة','جرّب صورة ثانية' in await g.inner_text('#phe'))
    await g.set_input_files('#phf',f('me.jpg','image/jpeg',base64.b64decode(big)));await g.wait_for_selector('#phgo');await g.wait_for_timeout(500)
    await g.click('#phgo');t('بدون موافقة ما بتنبعت','توافق' in await g.inner_text('#phe') and not await g.evaluate("__c.some(c=>c[1][1]==='set')"))
    await g.check('#pha');await g.screenshot(path=SH+'/ph0.png');await g.click('#phgo');await g.wait_for_selector('#phe .okbox')
    s=await g.evaluate("__c.find(c=>c[1][1]==='set')[1][2]");t('الصورة بتصغر قبل ما تنبعت',s['img'].startswith('data:image/jpeg;base64,/9j/') and len(s['img'])<=40000 and s['agree'] is True,(len(big),len(s['img'])))
    d=await g.evaluate("(async()=>{const i=new Image();i.src=__p.pending;await i.decode();return [i.naturalWidth,i.naturalHeight]})()");t('مربعة',d[0]==d[1] and d[0]>=240,d)
    t('بتقول بانتظار المركز','بانتظار موافقة المركز' in await g.inner_text('#phc'))
    t('ما بتنخزّن على الجهاز','base64' not in await g.evaluate("JSON.stringify(Object.assign({},localStorage))"))
    await g.click('#phd');await g.wait_for_timeout(300);t('شيل صورتي','انشالت' in await g.inner_text('#phc') and not await g.query_selector('#phd'))
    await g.evaluate("__off=true;menu()");await g.wait_for_timeout(300);t('إذا السيرفر ما بيعرفها: البطاقة مخفية والباقي شغّال',not await g.is_visible('#phc') and await g.is_visible('#cp'))
    t('ما في عرض زايد (الطاقم)',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0);await x.close()
    x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.add_init_script(M);await g.add_init_script(SM2.replace('IMG',json.dumps(s['img'])));await g.goto(PAGE);await g.wait_for_selector('[data-pw]')
    t('الرئيسية بتقول مين بعت صورة','سامر مثال' in await g.inner_text('#phDash'));await g.click('[data-pw]');await g.wait_for_selector('#phOk');await g.screenshot(path=SH+'/ph1.png',full_page=True)
    await g.click('#phOk');await g.wait_for_selector('#phDel');t('وافق: معتمدة، وانبعتت نفس الصورة اللي شافها','معتمدة' in await g.inner_text('#phStaff') and await g.evaluate("__ph.find(c=>c[0]==='ok')[1].img===__P.live"))
    await g.click('#phDel');await g.wait_for_timeout(300);t('المكتب بيشيلها','ما في صورة' in await g.inner_text('#phStaff'))
    t('ما في عرض زايد (النظام)',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    t('بدون أخطاء',not E,E);await b.close()
asyncio.run(go());print('النتيجة: كله نجح' if ok else 'في فشل');exit(0 if ok else 1)
