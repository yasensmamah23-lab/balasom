import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص رقم الواتساب بنموذج الحالة ببيانات وهمية: الأرقام العربية بتتحوّل، وتنبيه للرقم الغلط
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
D['saveCase']={'id':'B-9'}
C['B-9']=dict(C['B-1']);C['B-9']['c']=dict(id='B-9',status='استفسار',reqName='تجربة',reqPhone='0790000009',ptArea='الجبيهة',serviceType='companion',shift='12',total=475)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("__calls.push(a)","__calls.push(a);if(a==='saveCase')window.__save=p")
from playwright.async_api import async_playwright
import asyncio
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[];R=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    ok=lambda c,t:R.append(c) or print(('✅ ' if c else '❌ ')+t)
    J=lambda e:g.evaluate(e)
    ok(await J("waNum('٠٧٩٠٠٠٠٠٠٩')")=='962790000009','رابط الواتساب بيشتغل مع الأرقام العربية')
    for v,bad in [('0790000009',0),('+962 79 000 0009',0),('00971501234567',0),('079000000',1),('0501234567',1),('0690000000',1),('',0)]:
      ok(bool(await J(f"phoneProblem('{v}')"))==bool(bad),f'تنبيه الرقم {v!r}: {"بيطلع" if bad else "ما بيطلع"}')
    await g.click('#fab');await g.wait_for_selector('#more');await g.wait_for_timeout(300)
    await g.fill('[data-k=reqName]','تجربة');await g.fill('[data-k=reqPhone]','٠٧٩٠٠٠٠٠٠');await g.wait_for_timeout(100)
    ok(await g.input_value('[data-k=reqPhone]')=='079000000','الأرقام العربية بالخانة صارت 079…')
    h=await g.inner_text('.phint');print(h);ok('10 أرقام' in h,'تنبيه تحت الخانة');await g.screenshot(path='ph0.png')
    msgs=[];g.on('dialog',lambda d:(msgs.append(d.message),asyncio.ensure_future(d.dismiss())))
    await g.click('#save');await g.wait_for_timeout(400)
    ok(msgs and 'شكله غلط' in msgs[0] and not await J("window.__save"),'الحفظ بيسأل قبل، و«إلغاء» ما بيحفظ')
    await g.fill('[data-k=reqPhone]','٠٧٩٠٠٠٠٠٠٩');await g.wait_for_timeout(100)
    ok(await g.evaluate("!document.querySelector('.phint').offsetParent"),'الرقم الصح: التنبيه بيختفي')
    await g.click('#save');await g.wait_for_timeout(600)
    s=await J("window.__save");ok(s and s['c']['reqPhone']=='0790000009' and len(msgs)==1,'الرقم الصح بينحفظ بدون سؤال')
    await g.evaluate("go('case','B-1')");await g.wait_for_timeout(500);await g.click('#edit');await g.wait_for_selector('#save');await g.wait_for_timeout(300)
    ok(await g.evaluate("[...document.querySelectorAll('.phint')].every(e=>!e.offsetParent)"),'تعديل حالة رقمها صح: ما في تنبيه')
    ov=await J("document.documentElement.scrollWidth>innerWidth");ok(not ov,'ما في عرض زايد')
    ok(not E,f'بدون أخطاء {E}');print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
