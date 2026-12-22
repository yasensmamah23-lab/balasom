import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص صفحة «المتقدمين» ببيانات وهمية
exec(open('test_screens.py').read().split('SM="""')[0])
D['saveStaff']={'id':'s9'};D['getStaff']=dict(s=dict(id='s9',name='متقدم أ',type='مرافق',phone='0791111111',area='ماركا',active='نعم'),cases=[],payouts=[],repl=[]);C['B-1']['c']['ptArea']='ماركا'
APPS=[dict(key='P791111111',name='متقدم أ',phone='0791111111',type='مرافق',typeRaw='مرافق/ة',area='ماركا',exp='4',date='2026-12-20',staffId='',hidden=False,extra=[['الاسم الكامل','متقدم أ'],['سنوات الخبرة','4']]),
 dict(key='P782222222',name='متقدمة ب',phone='0782222222',type='ممرض',typeRaw='ممرض/ة',area='الهاشمي',exp='5',date='2026-12-15',staffId='s1',hidden=False,extra=[]),
 dict(key='P773333333',name='متقدم ج',phone='0773333333',type='مرافق',typeRaw='مرافق',area='طبربور',exp='',date='2026-12-10',staffId='',hidden=False,extra=[]),
 dict(key='P774444444',name='متقدم د',phone='0774444444',type='مرافق',typeRaw='مرافق',area='عمان',exp='',date='2026-12-01',staffId='',hidden=True,extra=[])]
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("__calls.push(a);","__calls.push(a);if(a==='saveStaff')window.__staff=p;")+";window.__ap=[];const _r=Object.getOwnPropertyDescriptor(window.google.script,'run');"
M+="""window.google.script.run.appAdmin=function(t,a,p){const g=ok;__ap.push([a,p]);setTimeout(()=>g(window.__noapp?{ok:false,error:'Script function not found: appAdmin'}:{ok:true,data:a==='list'?{cols:{},items:%s}:true}),30)}""" % json.dumps(APPS)
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(c,t,x=''): R.append(c);print(('✅ ' if c else '❌ ')+t,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(800)
    await g.evaluate("go('staff')");await g.wait_for_timeout(600);await g.click('#toApps');await g.wait_for_timeout(700)
    names=await g.evaluate("[...document.querySelectorAll('#al .card b')].map(e=>e.textContent)")
    ok(names==['متقدم أ','متقدمة ب','متقدم ج'],'من الطاقم: الكل، الأحدث أول، المخفي مش ظاهر',names)
    await g.screenshot(path='ap0.png')
    await g.click('[data-f="المخفيين"]');await g.wait_for_timeout(200)
    ok(await g.evaluate("[...document.querySelectorAll('#al .card b')].map(e=>e.textContent).join()")=='متقدم د','المخفيين')
    await g.click('[data-f="الكل"]');await g.click('[data-h="P773333333"]');await g.wait_for_timeout(400)
    ok(['hide',{'key':'P773333333'}] in await g.evaluate("__ap") and 'متقدم ج' not in await g.inner_text('#al'),'مش مناسب: بيختفي')
    await g.fill('#aq','الهاشمي');await g.wait_for_timeout(200)
    ok(await g.evaluate("[...document.querySelectorAll('#al .card b')].map(e=>e.textContent).join()")=='متقدمة ب','البحث بالمنطقة')
    ok(await g.is_visible('[data-so="s1"]'),'اللي بالطاقم: «ملفه بالطاقم» بدل «ضيفه»')
    await g.fill('#aq','');await g.click('[data-add="P791111111"]');await g.wait_for_timeout(300)
    v=await g.evaluate("[...document.querySelectorAll('.modal [data-k]')].reduce((o,e)=>(o[e.dataset.k]=e.value,o),{})")
    ok(v['name']=='متقدم أ' and v['phone']=='0791111111' and v['type']=='مرافق' and v['area']=='ماركا','ضيفه للطاقم: النموذج معبّى',v)
    await g.screenshot(path='ap1.png')
    await g.click('#ssv');await g.wait_for_timeout(700)
    ok((await g.evaluate("window.__staff"))['s']['name']=='متقدم أ','انحفظ بالطاقم بنفس طريقة الإضافة العادية')
    # من الحالة: رشّحلي
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.caseTab='team';go('case','B-1')");await g.wait_for_timeout(800)
    await g.click('#rec');await g.wait_for_timeout(700)
    names=await g.evaluate("[...document.querySelectorAll('#al .card b')].map(e=>e.textContent)")
    ok(names[0]=='متقدم أ' and 'متقدمة ب' not in names,'من الحالة (مرافق، ماركا): اللي من ماركا أول، والممرضين لا',names)
    ok('نفس المنطقة' in await g.inner_text('#al'),'علامة نفس المنطقة')
    await g.screenshot(path='ap2.png')
    await g.click('#bk');await g.wait_for_timeout(700)
    ok(await g.evaluate("!!document.querySelector('[data-t=team]')"),'رجوع للحالة')
    await g.evaluate("window.__noapp=1;go('apps','')");await g.wait_for_timeout(600)
    ok('ناقصها خطوة' in await g.inner_text('#app'),'قبل خطوة اللابتوب: رسالة واضحة')
    ok(await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'ما في عرض زايد')
    ok(not E,'بدون أخطاء',E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
