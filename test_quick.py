import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص «حالة سريعة» ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
D['saveCase']={'id':'B-9'}
C['B-9']=dict(C['B-1']);C['B-9']['c']=dict(id='B-9',status='استفسار',reqName='تجربة',reqPhone='0790000009',ptArea='الجبيهة',serviceType='companion',shift='12',total=475)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("__calls.push(a)","__calls.push(a);if(a==='saveCase')window.__save=p")
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.click('#fab');await g.wait_for_selector('#more');await g.wait_for_timeout(300)
    vis=await g.evaluate("[...document.querySelectorAll('#app input,#app select,#app textarea')].filter(e=>e.offsetParent).map(e=>e.dataset.k||e.type)")
    print('ظاهر:',vis);ok(set(vis)=={'reqName','reqPhone','text','startDate','number','select-one'},'4 خانات + أزرار الخدمة + دفعوا مقدماً');await g.screenshot(path='q0.png',full_page=True)
    await g.fill('[data-k=reqName]','تجربة');await g.fill('[data-k=reqPhone]','0790000009');await g.select_option('#aGov','عمّان');await g.fill('#aHay','الجبيهة');await g.click('[data-s="12"]')
    await g.click('#more');await g.wait_for_timeout(200)
    ok(await g.input_value('[data-k=reqName]')=='تجربة' and await g.input_value('[data-k=ptArea]')=='عمّان - الجبيهة','كل التفاصيل: اللي تعبّى بيضل')
    n=await g.evaluate("[...document.querySelectorAll('#app input,#app select,#app textarea')].filter(e=>e.offsetParent).length");ok(n>=30,f'النموذج الكامل ظاهر ({n})')
    ok(await g.evaluate("!document.querySelector('.qh')"),'ما ضل إشي مخفي');await g.screenshot(path='q1.png')
    await g.click('#save');await g.wait_for_timeout(600)
    s=await g.evaluate("window.__save");c=s['c'];print('انبعت:',{k:c.get(k) for k in('reqName','reqPhone','ptArea','serviceType','shift','startDate','days','basePrice','total','status')})
    ok(c['reqName']=='تجربة' and c['shift']=='12' and float(c['total'])>0,'الحفظ بنفس شكل النموذج الكامل والسعر من الجدول')
    await g.wait_for_selector('#miss');t=await g.inner_text('#miss');print(t);ok('اسم المريض' in t,'تنبيه ناقص معلومات');await g.screenshot(path='q2.png')
    await g.click('#missGo');await g.wait_for_selector('#save');await g.wait_for_timeout(300)
    ok(await g.evaluate("!document.querySelector('#more')&&!document.querySelector('.qh')"),'كمّل المعلومات: النموذج الكامل')
    # حالة جديدة ثانية: حفظ مباشر من الخانات القليلة
    await g.evaluate("go('dash')");await g.wait_for_timeout(500);await g.click('#fab');await g.wait_for_selector('#more');await g.wait_for_timeout(200)
    await g.fill('[data-k=reqName]','تجربة2');await g.click('#save');await g.wait_for_timeout(500);ok((await g.evaluate("window.__save"))['c']['reqName']=='تجربة2','حفظ مباشر من الحالة السريعة')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
