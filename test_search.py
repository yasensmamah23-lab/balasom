import asyncio
exec(open('test_screens.py').read().split('\nasync def go')[0])
# عنوان كامل وهمي لحالة وحدة: القائمة بتبيّن المحافظة والحي بس، والبحث بالشارع بيضل يلاقيها
_o=json.dumps(D);D['listCases'][1]['ptArea']='الزرقاء - حي تجريبي - شارع الوهم';M=M.replace(_o,json.dumps(D))
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    await g.evaluate("go('cases')");await g.wait_for_timeout(500);ok=True
    for q,exp in [('الحجه ام علي',['B-2']),('ابو سامي',['B-3']),('٠٧٩٠٠',['B-1','B-2','B-3']),('+962 79 000',['B-1','B-2','B-3']),('b-1',['B-1']),('سامر',['B-1','B-2','B-3']),('شارع الوهم',['B-2']),('حي تجريبي',['B-2']),('زززز',[]),('',['B-1','B-2','B-3'])]:
      await g.fill('#q',q);await g.wait_for_timeout(150)
      got=await g.evaluate("[...document.querySelectorAll('#cl [data-c]')].map(e=>e.dataset.c)")
      r=got==exp;ok&=r;print('✅' if r else '❌',repr(q),got)
    await g.fill('#q','');await g.wait_for_timeout(150)
    t=await g.evaluate("document.querySelector('#cl [data-c=\"B-2\"] .mut').textContent")
    r='الزرقاء - حي تجريبي' in t and 'شارع' not in t;ok&=r;print('✅' if r else '❌','القائمة بدون الشارع',repr(t.strip()))
    t=await g.evaluate("document.querySelector('#cl [data-c=\"B-1\"] .mut').textContent")
    r='طبربور' in t;ok&=r;print('✅' if r else '❌','العنوان القديم زي ما هو',repr(t.strip()))
    await g.screenshot(path='srch0.png')
    await g.fill('#q','الحجه');await g.wait_for_timeout(200);await g.screenshot(path='srch.png')
    print('✅ بدون أخطاء' if not E else '❌',E);print('النتيجة:','كله نجح' if ok and not E else 'في فشل');await b.close()
from playwright.async_api import async_playwright
asyncio.run(go())
