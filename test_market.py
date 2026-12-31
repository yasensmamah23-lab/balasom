# فحص طلبات «اطلب ممرض» بالنظام ببيانات وهمية: SYS=…/system/index.html python3 test_market.py
import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
src=open('test_screens.py').read().split('async def go():')[0]; exec(src)
GS=dict(s=dict(id='s1',name='سامر مثال',type='مرافق',area='عمان',phone='0791111111',active='نعم',rating='4'),cases=[],payouts=[],repl=[])
M=M.replace('const D=','const D=Object.assign({getStaff:%s},'%json.dumps(GS,ensure_ascii=False),1).replace(',C=','),C=',1)
from playwright.async_api import async_playwright
REQ=[dict(id='R1',at='2026-12-30 10:00',name='أبو مثال',phone='0790000000',area='عمان - خلدا',service='مرافق',shift='12',startDate='2027-01-02',pick='سامر (مرافق)',pickStaffId='s1',note='عمره 80',status='جديد',caseId=''),
     dict(id='R0',at='2026-12-29 10:00',name='قديم',phone='0780000000',area='الزرقاء',service='ممرض',shift='',startDate='',pick='',pickStaffId='',note='',status='صار حالة',caseId='B-1')]
CK=[dict(id='K1',at='2026-12-30 11:00',ref='T-4821',via='واتساب',service='مرافق',gov='الزرقاء',sex='ست',pick='سامر (مرافق)',pickStaffId='s1',out='',status='جديد'),
    dict(id='K2',at='2026-12-30 09:00',ref='T-1957',via='اتصال',service='',gov='إربد',sex='',pick='',pickStaffId='',out='برّا التغطية',status='جديد')]
WK=dict(amman=3,zarqa=2,out=1,none=0)
MK="""window.__mk=[];window.__mkShow={};const _iv=setInterval(()=>{if(window.google&&google.script&&google.script.run&&!google.script.run.marketAdmin){const R=google.script.run;let ok2;const ws=R.withSuccessHandler;R.withSuccessHandler=function(f){ok2=f;return ws.call(this,f)};R.marketAdmin=function(t,a,p){__mk.push([a,p]);const g=ok2;setTimeout(()=>g({ok:true,data:a==='get'?{show:__mkShow,requests:%s,...(window.__old?{}:{clicks:%s,week:%s})}:a==='show'?(__mkShow[p.staffId]=!!p.on,{on:!!p.on}):{}}),20)};clearInterval(_iv)}},1)"""%tuple(json.dumps(v,ensure_ascii=False) for v in (REQ,CK,WK))
ok=True
def t(n,c,x=''):
  global ok; ok=ok and bool(c); print(('✅ ' if c else '❌ ')+n,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.add_init_script(M);await g.add_init_script(MK);await g.goto(PAGE);await g.wait_for_timeout(1200)
    box=await g.inner_text('#mkBox');t('الرئيسية: سطر واحد بالطلبات الجديدة بس','طلبات جديدة' in box and await g.inner_text('#mkBox .cnt')=='3' and 'قديم' not in box,box)
    t('سطر الأسبوع','عمّان 3 · الزرقاء 2 · برّا 1' in box)
    sh=os.environ.get('SHOT','/tmp');await g.screenshot(path=sh+'/mk0.png')
    await g.click('#mkBox [data-g]');rows=await g.evaluate("[...document.querySelectorAll('#mkBox [data-mk]')].map(e=>e.innerText.replace(/\\s+/g,' '))")
    t('الأحدث أول، برقم الطلب والعلامة','T-4821 — واتساب' in rows[0] and 'أبو مثال' in rows[1] and 'T-1957 — اتصال — إربد برّا التغطية' in rows[2] and 'برّا التغطية' not in rows[0],rows)
    await g.screenshot(path=sh+'/mk_clicks.png')
    await g.click('#mkBox [data-mk="2"]');await g.wait_for_selector('#mkc');m=await g.inner_text('.modal');t('كبسة اتصال: تفاصيل بدون رقم أهل','T-1957' in m and 'المكالمات' in m and 'برّا التغطية' in m);await g.click('#mkx');await g.wait_for_timeout(500)
    t('شيله',['drop',{'id':'K2'}] in await g.evaluate("__mk"))
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('dash')");await g.wait_for_timeout(700)
    if not await g.is_visible('#mkBox [data-mk="0"]'): await g.click('#mkBox [data-g]')
    await g.click('#mkBox [data-mk="0"]');await g.wait_for_selector('#mkc');await g.screenshot(path=sh+'/mk_click1.png')
    small=await g.evaluate("[...document.querySelectorAll('.modal button')].filter(e=>!e.classList.contains('btn')||e.offsetHeight<42).length");t('الأزرار btn و42 أو أكثر',small==0)
    await g.click('#mkc');await g.wait_for_selector('[data-k="notes"]',state='attached');await g.wait_for_timeout(300)
    v=await g.evaluate("[...document.querySelectorAll('[data-k]')].reduce((o,e)=>(o[e.dataset.k]=e.value,o),{})");t('حوّله لحالة: رقم الطلب بالملاحظة','T-4821' in (v.get('notes') or ''),v.get('notes'))
    await g.evaluate("S.dirty=false;S.mkPre=null;go('dash')");await g.wait_for_timeout(700)
    if not await g.is_visible('#mkBox [data-mk="1"]'): await g.click('#mkBox [data-g]')
    await g.click('#mkBox [data-mk="1"]');await g.wait_for_selector('#mkc')
    m=await g.inner_text('.modal');t('تفاصيل الطلب','سامر (مرافق)' in m and 'عمره 80' in m and '0790000000' in m)
    await g.screenshot(path=sh+'/mk1.png')
    await g.click('#mkc');await g.wait_for_selector('[data-k="reqName"]',state='attached');await g.wait_for_timeout(300)
    v=await g.evaluate("[...document.querySelectorAll('[data-k]')].reduce((o,e)=>(o[e.dataset.k]=e.value,o),{})")
    t('النموذج معبّى من الطلب',v.get('reqName')=='أبو مثال' and v.get('reqPhone')=='0790000000' and v.get('startDate')=='2027-01-02',{k:v.get(k) for k in['reqName','reqPhone','startDate','notes']})
    t('الملاحظة فيها مصدر الطلب','اطلب ممرض' in (v.get('notes') or '') )
    await g.evaluate("S.dirty=false;go('staffOne','s1')");await g.wait_for_timeout(900)
    st=await g.inner_text('#mkStaff');t('صفحة الشخص: مش ظاهر','مش ظاهر' in st,st)
    await g.click('#mkT');await g.wait_for_timeout(400);st=await g.inner_text('#mkStaff')
    t('فرجيه بيسأل وبيصير ظاهر','ظاهر للأهل' in st and ['show',{'staffId':'s1','on':True}] in await g.evaluate("__mk"),st)
    await g.screenshot(path=sh+'/mk2.png')
    await g.evaluate("window.__old=1;S.dirty=false;go('dash')");await g.wait_for_timeout(700);box=await g.inner_text('#mkBox')
    t('قبل خطوة اللابتوب: ناقصها خطوة، والنموذج شغّال','ناقصها خطوة' in box and 'طلبات جديدة' in box,box)
    t('ما في عرض زايد',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    t('بدون أخطاء',not E,E);await b.close()
asyncio.run(go());print('النتيجة: كله نجح' if ok else 'في فشل');exit(0 if ok else 1)
