import os,asyncio,json,datetime
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص تمديد الباقة وانتهائها ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]
src=src.replace('M="""','#M').split('\n')
exec('\n'.join(l for l in src if not l.startswith('M=')))
D['getBoot']['settings']['pay']={'companion':{'12':[15,90,375],'8':[12,75,300],'24':[20,140,375]},'nurse':{'12':[25,170,700],'8':[20,140,600],'24':[50,340,1400]}}
TD=datetime.date.today()
iso=lambda d:d.isoformat()
def setc(end_off,status='شغّال'):
  c=C['B-1']['c']; start=TD-datetime.timedelta(days=27-end_off)
  c.update(status=status,serviceType='companion',shift='12',startDate=iso(start),days='28',endDate=iso(start+datetime.timedelta(days=27)),basePrice='475',discount='0',total=475,staffPay='375',pkgLabel='1 شهر',notes='ملاحظة قديمة')
  C['B-1']['installments']=[dict(id='i1',dueDate=iso(start),amount=475)]
MLINE=[l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0]
def mk():
  g={'D':D,'C':C,'json':json}; exec(MLINE,g); return g['M']
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    async def page(end_off,status='شغّال'):
      setc(end_off,status)
      M=mk()
      x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
      g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
      await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(600)
      await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_selector('#extBox');await g.wait_for_timeout(300)
      return g,E
    # بعيدة
    g,E=await page(20);t=await g.inner_text('#extBox');ok('الباقة لحد' in t and 'تمديد' in t,'باقة بعيدة: سطر صغير + زر تمديد');await g.screenshot(path='e0.png')
    # قرّبت
    g,E=await page(2);t=await g.inner_text('#extBox');ok('بعد 2 أيام' in t and 'رسالة تجديد' in t,'باقي يومين: تنبيه + رسالة تجديد');await g.screenshot(path='e1.png')
    await g.click('#extWa');await g.wait_for_selector('#wt');ok('بتخلص بتاريخ' in await g.input_value('#wt'),'رسالة التجديد للأهل');await g.evaluate("document.querySelectorAll('.modal-bg').forEach(m=>m.remove())")
    await g.click('#extGo');await g.wait_for_selector('#extSave');await g.wait_for_timeout(200)
    ok(await g.input_value('#extP')=='475' and await g.input_value('#extS')=='375','شهر 12 ساعة: 475 للأهل و375 للمرافق من الجدول');await g.screenshot(path='e2.png')
    await g.click('#extQ [data-d="7"]');ok(await g.input_value('#extP')=='160','أسبوع: 160');
    await g.click('#extQ [data-d="30"]');await g.fill('#extP','480')
    await g.evaluate("__calls.length=0");await g.click('#extSave');await g.wait_for_timeout(700)
    pl=await g.evaluate("window.__last");
    # نجيب آخر saveCase من الطلبات
    calls=await g.evaluate("__calls");ok('saveCase' in calls,'انبعت saveCase')
    await b.close() if False else None
    # نلتقط الحمولة بنسخة ثانية مع تسجيل الوسائط
    x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g2=await x.new_page()
    setc(2);M=mk()
    M=M.replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);")
    g2.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g2.add_init_script(M);await g2.goto(PAGE);await g2.wait_for_timeout(600);await g2.evaluate("S.caseTab='sum';go('case','B-1')");await g2.wait_for_selector('#extGo')
    await g2.click('#extGo');await g2.wait_for_selector('#extSave');await g2.fill('#extP','480');await g2.click('#extSave');await g2.wait_for_timeout(700)
    P=await g2.evaluate("__P.filter(x=>x[0]==='saveCase').map(x=>x[1])[0]");c=P['c'];old=C['B-1']['c']
    new_end=datetime.date.fromisoformat(old['endDate'])+datetime.timedelta(days=30)
    ok(c['days']==str(28+30),'الأيام زادت 30 (فتاريخ الانتهاء بيتمدّد لحاله): '+c['days'])
    ok(c['basePrice']=='955' and c['total']==955,'الإجمالي صار 475+480=955')
    ok(c['staffPay']=='750','أجرة المرافق 375+375')
    ok('تمديد 1 شهر' in c['pkgLabel'] and '🔁 تمديد' in c['notes'] and 'ملاحظة قديمة' in c['notes'],'الباقة والملاحظات فيها سطر التمديد بدون ما تنمسح القديمة')
    ins=P['installments'];ok(len(ins)==2 and ins[0]['amount']==475 and ins[1]['amount']==480 and ins[1]['dueDate']==iso(datetime.date.fromisoformat(old['endDate'])+datetime.timedelta(days=1)),'الدفعة القديمة ضلت + دفعة التمديد بأول يوم فيه')
    ok(c['ptName']==old['ptName'] and c['staffId']==old['staffId'] and c['reqPhone']==old['reqPhone'],'نفس المريض والأهل والمرافق')
    ok(not any(x[0]=='setStatus' for x in await g2.evaluate("__P")),'حالة شغّالة: ما تغيّرت المرحلة')
    # 3 أيام بالأسبوع لمدة أسبوعين
    x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g4=await x.new_page()
    setc(2);M=mk().replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);");g4.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g4.add_init_script(M);await g4.goto(PAGE);await g4.wait_for_timeout(600);await g4.evaluate("S.caseTab='sum';go('case','B-1')");await g4.wait_for_selector('#extGo')
    await g4.click('#extGo');await g4.wait_for_selector('#extSave');DAYS=lambda: [g4.click(f'#extW [data-w="{k}"]') for k in (6,1,3)]
    for f in DAYS(): await f
    await g4.click('#extQ [data-d="14"]');await g4.wait_for_timeout(150)
    ok(await g4.input_value('#extP')=='150' and await g4.input_value('#extS')=='90','3 أيام × أسبوعين = 6 أيام: 6×25=150 للأهل و6×15=90 للطاقم')
    t=await g4.inner_text('#extL');ok('3 أيام بالأسبوع' in t and '6 أيام دوام' in t,'الملخص بيشرح الحسبة: '+t.replace('\n',' | '));await g4.screenshot(path='e4.png')
    await g4.fill('#extP','200');await g4.click('#extQ [data-d="14"]') if False else None
    ok(await g4.input_value('#extP')=='200' and 'رجّع سعر الجدول' in await g4.inner_text('#extMan'),'مبلغ بالإيد بيضل، وبيبيّن سعر الجدول جنبه')
    await g4.click('#extRst');ok(await g4.input_value('#extP')=='150','«رجّع سعر الجدول» بترجّع 150')
    await g4.click('#extQ [data-d=""]');await g4.fill('#extD','3');ok(await g4.input_value('#extP')=='225','غير هيك: 3 أسابيع × 3 أيام = 9 × 25 = 225')
    await g4.click('#extW [data-w="all"]');ok(await g4.input_value('#extD')=='21','رجوع لكل يوم: 3 أسابيع صارت 21 يوم')
    for f in DAYS(): await f
    await g4.click('#extQ [data-d="14"]');await g4.click('#extSave');await g4.wait_for_timeout(700)
    P=await g4.evaluate("__P.filter(x=>x[0]==='saveCase').map(x=>x[1])[0]");c=P['c']
    ok(c['days']==str(28+14),'التاريخ تمدّد أسبوعين: '+c['days']);ok(c['basePrice']=='625' and c['staffPay']=='465','الإجمالي 475+150 والأجرة 375+90')
    ok('3 أيام بالأسبوع' in c['pkgLabel'] and '6 أيام دوام' in c['notes'],'الباقة والملاحظة فيهم 3 أيام بالأسبوع: '+c['pkgLabel'])
    ok(P['installments'][-1]['amount']==150,'دفعة التمديد 150')
    ok('أيام الدوام: السبت، الاثنين، الأربعاء' in c['notes'],'الملاحظة فيها أيام الدوام: '+c['notes'].split(chr(10))[-1])
    # التقويم: تواريخ محددة مش ورا بعض
    x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g6=await x.new_page()
    setc(2);M=mk().replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);");g6.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g6.add_init_script(M);await g6.goto(PAGE);await g6.wait_for_timeout(600);await g6.evaluate("S.caseTab='sum';go('case','B-1')");await g6.wait_for_selector('#extGo')
    await g6.click('#extGo');await g6.wait_for_selector('#extSave');await g6.click('#extW [data-w="cal"]')
    ok(await g6.is_visible('#extCal') and not await g6.is_visible('#extFrom') and not await g6.is_visible('#extQ'),'التقويم بيطلع، والمدة وتاريخ البداية بيختفوا')
    END=datetime.date.fromisoformat(C['B-1']['c']['endDate'])
    ok(await g6.is_disabled(f'[data-dt="{iso(END)}"]') if await g6.query_selector(f'[data-dt="{iso(END)}"]') else True,'أيام الباقة القديمة مقفولة')
    PK=[END+datetime.timedelta(days=k) for k in (2,6,7,15)]
    for d in PK:
      while not await g6.query_selector(f'[data-dt="{iso(d)}"]'): await g6.click('#calN')
      await g6.click(f'[data-dt="{iso(d)}"]')
    await g6.click(f'[data-dt="{iso(PK[-1])}"]');await g6.click(f'[data-dt="{iso(PK[-1])}"]')  # شيل ورجّع
    ok(await g6.input_value('#extP')=='100' and await g6.input_value('#extS')=='60','4 أيام من التقويم: 4×25=100 و4×15=60')
    t=await g6.inner_text('#extL');ok('4 أيام دوام من التقويم' in t,'الملخص: '+t.replace(chr(10),' | '));ok(await g6.input_value('#extDue')==iso(PK[0]),'موعد الدفعة أول يوم مختار')
    await g6.evaluate("document.querySelector('.modal-bg .modal,.modal-bg>div').scrollTop=0") if False else None
    await g6.screenshot(path='e5.png',full_page=False)
    await g6.click('#extSave');await g6.wait_for_timeout(700)
    P=await g6.evaluate("__P.filter(x=>x[0]==='saveCase').map(x=>x[1])[0]");c=P['c'];st=datetime.date.fromisoformat(C['B-1']['c']['startDate'])
    ok(c['days']==str((PK[-1]-st).days+1),'التاريخ لحد آخر يوم مختار: '+c['days'])
    ok('التواريخ: '+'، '.join(iso(d) for d in PK) in c['notes'] and c['basePrice']=='575','الملاحظة فيها التواريخ والإجمالي 475+100')
    await g6.evaluate("CUR.c.notes="+json.dumps(c['notes']))
    ok(await g6.evaluate(f"offDay(CUR.c,'{iso(PK[0]+datetime.timedelta(days=1))}')") and not await g6.evaluate(f"offDay(CUR.c,'{iso(PK[1])}')"),'يوم مش مختار = عطلة، يوم مختار = دوام')
    # الرئيسية: يوم عطلة ما بيذكّر الطاقم
    WDN=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد'];tdn=WDN[TD.weekday()];other=[d for d in WDN if d!=tdn][:2]
    for off in (True,False):
      days=other if off else [tdn]
      C['B-1']['c']['notes']='🔁 تمديد أسبوعين من '+iso(TD-datetime.timedelta(days=3))+' لـ '+iso(TD+datetime.timedelta(days=10))+' — أيام الدوام: '+'، '.join(days)+' (x)'
      C['B-1']['reports']=[];M=mk();x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g5=await x.new_page()
      await g5.add_init_script(M);await g5.goto(PAGE);await g5.wait_for_timeout(700);await g5.click('[data-q="B-1"]');await g5.wait_for_timeout(500)
      body=await g5.inner_text('body')
      if off: ok('مش يوم دوام' in body and not await g5.query_selector('#wt'),'يوم عطلة: «اليوم مش يوم دوام» بدل تذكير الطاقم')
      else: ok(await g5.query_selector('#wt') is not None,'يوم دوام: بيفتح تذكير الطاقم زي قبل')
    # خلصت وما تمدّدت
    g,E=await page(-2);t=await g.inner_text('#extBox');ok('خلصت' in t and 'أنهي الحالة' in t and 'رسالة تجديد' in t,'خلص التاريخ: «بدك تمدّد ولا تنهيها؟» بثلاث أزرار');await g.screenshot(path='e3.png')
    await g.evaluate("window.google.script.run.api=((o)=>function(t,a,p){(window.__P=window.__P||[]).push([a,p]);return o.call(this,t,a,p)})(window.google.script.run.api)")
    await g.click('#extEnd');await g.wait_for_timeout(500);ok(await g.evaluate("(__P||[]).some(x=>x[0]==='setStatus'&&x[1].status==='منتهي')"),'«أنهي الحالة» بتخليها منتهية')
    # منتهية وبدهم يرجعوا
    x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g3=await x.new_page();setc(-5,'منتهي');M=mk()
    M=M.replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);");g3.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g3.add_init_script(M);await g3.goto(PAGE);await g3.wait_for_timeout(600);await g3.evaluate("S.caseTab='sum';go('case','B-1')");await g3.wait_for_selector('#extGo')
    ok('منتهية' in await g3.inner_text('#extBox'),'حالة منتهية: بتقول منتهية ومعها تمديد');await g3.click('#extGo');await g3.wait_for_selector('#extSave');await g3.click('#extQ [data-d="7"]');await g3.click('#extSave');await g3.wait_for_timeout(700)
    ok(await g3.evaluate("__P.some(x=>x[0]==='setStatus'&&x[1].status==='شغّال')"),'تمديد حالة منتهية بيرجّعها شغّالة')
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
