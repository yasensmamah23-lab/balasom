import os,asyncio,json
# فحص صفحة الأهل ببيانات وهمية. AHL=/path/to/ahl/index.html
PAGE='file://'+os.path.abspath(os.environ.get('AHL','index.html'))
DATA=dict(pt=dict(name='الحاج أبو خالد',age='78',diagnosis='جلطة قديمة',chronic='سكري',meds='أسبرين',allergy='',mobility='بيمشي بمساعدة',devices='',service='مرافق — 12 ساعات',startDate='2026-12-01',endDate='2026-12-30'),
 fin=dict(total=475,paid=200,remaining=275,label='شهر',due=[dict(date='2026-12-20',amount=275)],payments=[dict(date='2026-12-01',amount=200)]),
 reports=[dict(date='2026-12-18',items=[['التقييم العام','مستقر'],['الضغط (مثال 120/80)','130/80'],['الأكل والشرب','أكل منيح'],['ملاحظات','<b>تجربة</b>']]),dict(date='2026-12-17',items=[['التقييم العام','مستقر']])])
M="""window.__calls=[];window.__mock=(fn,a)=>{__calls.push(fn);return new Promise(r=>setTimeout(()=>r(
 fn==='familyLogin'?(a[0]==='9000000001'&&a[1]==='x1'?{ok:true,token:'t'}:{ok:false,error:'الرقم الوطني أو كلمة السر غلط'}):
 fn==='familyGet'?(a[0]==='t'?{ok:true,data:%s}:{ok:false,auth:true,error:'خلصت الجلسة، ادخلوا من جديد'}):{ok:true}),40))}"""%json.dumps(DATA)
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(300)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.screenshot(path='f0.png')
    await g.fill('#nid','123');await g.click('#go');ok('10 أرقام' in await g.inner_text('.err'),'رقم ناقص بيطلع تنبيه')
    await g.fill('#nid','9000000001');await g.fill('#pw','غلط');await g.click('#go');await g.wait_for_timeout(300);ok('غلط' in await g.inner_text('.err'),'كلمة سر غلط')
    await g.fill('#nid','9000000001');await g.fill('#pw','x1');await g.click('#go');await g.wait_for_selector('.tabs');await g.wait_for_timeout(200)
    ok(await g.evaluate("!!document.querySelector('details[open]')"),'التقارير بتفتح أول');ok(await g.evaluate("!document.querySelector('#tc b b')"),'نص التقرير ما بينفّذ HTML');await g.screenshot(path='f1.png',full_page=True)
    await g.click('[data-t=pay]');t=await g.inner_text('#tc');ok('475' in t and '200' in t and '275' in t,'الدفعات: السعر والمدفوع والضايل');await g.screenshot(path='f2.png',full_page=True)
    await g.click('[data-t=pt]');t=await g.inner_text('#tc');ok('جلطة' in t and 'الحساسية' not in t,'المعلومات (الفاضي ما بيطلع)');await g.screenshot(path='f3.png',full_page=True)
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    st=await g.evaluate("JSON.stringify(Object.assign({},localStorage))");ok('جلطة' not in st and 'خالد' not in st,'ما في بيانات مريض على الجهاز: '+st)
    await g.reload();await g.wait_for_selector('.tabs');ok(True,'بعد التحديث بيضل داخل')
    await g.click('#out');await g.wait_for_selector('#nid');ok(await g.evaluate("localStorage.getItem('fam')")is None,'خروج بيمسح الدخول')
    await g.evaluate("localStorage.setItem('fam','قديم')");await g.reload();await g.wait_for_selector('.err');ok('خلصت' in await g.inner_text('.err'),'جلسة خالصة بترجع للدخول')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
