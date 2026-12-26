import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص أيام الدوام بنموذج الحالة (أيام بالأسبوع أو تقويم) ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]
exec('\n'.join(l for l in src.split('\n') if not l.startswith('M=')))
D['getBoot']['settings']['pay']={'companion':{'12':[15,90,375],'8':[12,75,300],'24':[20,140,375]},'nurse':{'12':[25,170,700],'8':[20,140,600],'24':[50,340,1400]}}
D['saveCase']={'id':'B-1'}
MLINE=[l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0]
def mk():
  g={'D':D,'C':C,'json':json}; exec(MLINE,g); return g['M'].replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);")
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");ok=lambda c,t:print(('✅ ' if c else '❌ ')+t);E=[]
    async def pg():
      x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page()
      g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
      await g.add_init_script(mk());await g.goto(PAGE);await g.wait_for_timeout(700);return g
    v=lambda g,k:g.input_value(f'[data-k="{k}"]')
    # حالة جديدة: الحالة السريعة ما فيها أيام الدوام
    g=await pg();await g.evaluate("go('form')");await g.wait_for_selector('#save');await g.wait_for_timeout(300)
    ok(not await g.is_visible('#wdBox'),'الحالة السريعة: أيام الدوام مخفية (بدون عجقة)')
    await g.click('#more');ok(await g.is_visible('#wdBox'),'«كل التفاصيل»: أيام الدوام ظاهرة، و«كل يوم» مختار')
    await g.click('#seg [data-t="companion"]');await g.click('#seg2 [data-s="12"]')
    await g.fill('[data-k="startDate"]','2027-01-02');await g.click('#quick [data-d="30"]')
    ok(await v(g,'basePrice')=='475','كل يوم شهر: 475 من الجدول زي قبل')
    for k in (6,1,3): await g.click(f'#fW [data-w="{k}"]')
    ok(await v(g,'basePrice')=='325','سبت/اثنين/أربعاء لشهر من 2/1: 13 يوم دوام × 25 = 325 ('+await v(g,'basePrice')+')')
    ok('شهر، 3 أيام بالأسبوع (13 يوم دوام)' in await g.inner_text('#plabel'),'السطر: '+await g.inner_text('#plabel'))
    ok('أيام الدوام: السبت، الاثنين، الأربعاء' in await v(g,'pkgLabel'),'الباقة: '+await v(g,'pkgLabel'))
    await g.click('#paySug');ok(await v(g,'staffPay')=='195','اقتراح الأجرة 13 × 15 = 195')
    await g.fill('[data-k="days"]','10');await g.fill('[data-k="startDate"]','2027-01-05');await g.dispatch_event('[data-k="startDate"]','change');ok(await v(g,'basePrice')=='100','10 أيام من الثلاثاء 5/1: 4 أيام دوام = 100 ('+await v(g,'basePrice')+')')
    await g.screenshot(path='sc0.png',full_page=False)
    # التقويم
    await g.click('#fW [data-w="cal"]');ok(await g.is_visible('#fCal') and not await g.is_visible('#dateRow'),'التقويم بيطلع، وتاريخ البداية والمدة بيختفوا')
    while not await g.query_selector('[data-dt="2027-01-05"]'): await g.click('#calN')
    for d in ('2027-01-05','2027-01-09','2027-01-14'): await g.click(f'[data-dt="{d}"]')
    ok(await v(g,'basePrice')=='75' and await v(g,'startDate')=='2027-01-05' and await v(g,'days')=='10','3 تواريخ: 75، البداية 5/1، 10 أيام لحد 14/1')
    ok('التواريخ: 2027-01-05، 2027-01-09، 2027-01-14' in await v(g,'pkgLabel'),'الباقة فيها التواريخ')
    await g.evaluate("document.getElementById('fCal').scrollIntoView()");await g.screenshot(path='sc1.png')
    await g.fill('[data-k="reqName"]','تجربة');await g.fill('[data-k="reqPhone"]','0791234567');await g.evaluate("__P.length=0");await g.click('#save');await g.wait_for_timeout(600)
    P=await g.evaluate("__P.filter(x=>x[0]==='saveCase').map(x=>x[1])[0]");c=P['c']
    ok(c['basePrice']=='75' and c['startDate']=='2027-01-05' and c['days']=='10' and 'التواريخ:' in c['pkgLabel'],'الحفظ بيبعت التقويم صح')
    # تعديل حالة فيها أيام وتمديد
    C['B-1']['c'].update(status='شغّال',serviceType='companion',shift='12',startDate='2027-01-02',days='44',endDate='2027-02-14',basePrice='475',discount='0',pkgLabel='1 شهر، 3 أيام بالأسبوع (13 يوم دوام) — أيام الدوام: السبت، الاثنين، الأربعاء + تمديد أسبوعين (السبت، الاثنين، الأربعاء)',notes='🔁 تمديد أسبوعين، 3 أيام بالأسبوع (6 أيام دوام) من 2027-02-01 لـ 2027-02-14 بـ 150 د.أ — أيام الدوام: الخميس، الجمعة (2027-01-20)')
    g=await pg();await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_selector('#edit');await g.wait_for_timeout(300)
    ok(await g.evaluate("offDay(CUR.c,'2027-01-05')")=='دوامها: السبت، الاثنين، الأربعاء','الثلاثاء 5/1 بالباقة الأصلية: عطلة')
    ok(await g.evaluate("offDay(CUR.c,'2027-01-04')") is None,'الاثنين 4/1: دوام')
    ok(await g.evaluate("offDay(CUR.c,'2027-02-04')") is None and await g.evaluate("offDay(CUR.c,'2027-02-06')")=='دوامها: الخميس، الجمعة','بالتمديد: أيامه هو (خميس/جمعة)')
    await g.click('#edit');await g.wait_for_selector('#fW');await g.wait_for_timeout(300)
    on=await g.evaluate("[...document.querySelectorAll('#fW .chip.on')].map(x=>x.dataset.w).join()")
    ok(on=='6,1,3','بالتعديل الأيام مختارة: '+on)
    await g.click('#fW [data-w="5"]');ok((await v(g,'pkgLabel')).endswith('+ تمديد أسبوعين (السبت، الاثنين، الأربعاء)'),'جزء التمديد بالباقة ما انمسح')
    # التمديد بياخد أيام آخر الباقة
    C['B-1']['c']['notes']='';C['B-1']['c']['pkgLabel']='1 شهر، 3 أيام بالأسبوع (13 يوم دوام) — أيام الدوام: السبت، الاثنين، الأربعاء'
    g=await pg();await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_selector('#extGo');await g.click('#extGo');await g.wait_for_selector('#extSave')
    on=await g.evaluate("[...document.querySelectorAll('#extW .chip.on')].map(x=>x.dataset.w).join()");ok(on=='6,1,3','التمديد بيبلّش بنفس أيام الحالة: '+on)
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
