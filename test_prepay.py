import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص «دفعوا مقدماً» بالحالة الجديدة ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
D['saveCase']={'id':'B-9'}
C['B-9']=dict(C['B-1']);C['B-9']['c']=dict(id='B-9',status='استفسار',reqName='تجربة',reqPhone='0790000009',ptArea='الجبيهة',serviceType='companion',shift='12',total=475)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("__calls.push(a)","__calls.push(a);(window.__P=window.__P||[]).push([a,p])")
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(c,t,x=''): R.append(c);print(('✅ ' if c else '❌ ')+t,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[];DL=[]
    g.on('pageerror',lambda e:E.append(str(e)))
    ANS=[False]
    async def dlg(d): DL.append(d.message);await (d.accept() if ANS[0] else d.dismiss())
    g.on('dialog',lambda d:asyncio.ensure_future(dlg(d)))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    calls=lambda a:g.evaluate(f"(window.__P||[]).filter(x=>x[0]==='{a}').map(x=>x[1])")
    await g.click('#fab');await g.wait_for_selector('#more');await g.wait_for_timeout(300)
    ok(await g.is_visible('#preAmt'),'خانة «دفعوا مقدماً» ظاهرة بالحالة السريعة')
    await g.screenshot(path='pp0.png')
    await g.fill('[data-k=reqName]','تجربة');await g.click('#save');await g.wait_for_timeout(700)
    ok(len(await calls('saveCase'))==1 and len(await calls('addPayment'))==0,'بدون مبلغ: حالة بس، بدون دفعة')
    await g.evaluate("go('dash')");await g.wait_for_timeout(500);await g.click('#fab');await g.wait_for_selector('#more');await g.wait_for_timeout(300)
    await g.fill('[data-k=reqName]','تجربة');await g.fill('#preAmt','9999');await g.click('#save');await g.wait_for_timeout(500)
    ok(len(DL)==1 and 'أكبر من الإجمالي' in DL[0] and len(await calls('saveCase'))==1,'أكبر من الإجمالي: بيسأل، والرفض ما بيحفظ',DL)
    await g.fill('#preAmt','100');await g.select_option('#preM','كاش');await g.click('#save');await g.wait_for_timeout(900)
    pa=await calls('addPayment')
    ok(len(await calls('saveCase'))==2 and len(pa)==1 and float(pa[0]['amount'])==100 and pa[0]['caseId']=='B-9' and pa[0]['method']=='كاش','100 كاش: حالة + دفعة مستلمة وحدة',pa)
    ok(await g.evaluate("location.hash.includes('B-9')||document.body.textContent.includes('B-9')"),'بعد الحفظ بتفتح الحالة')
    await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_timeout(700);await g.click('#edit');await g.wait_for_timeout(700)
    ok(not await g.query_selector('#preAmt'),'تعديل حالة: الخانة مش موجودة')
    ok(await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'ما في عرض زايد')
    ok(not E,'بدون أخطاء',E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
