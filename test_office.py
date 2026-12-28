# فحص أدوات المكتب ببيانات وهمية: تنبيه التقارير الناقصة، ملخص الشهر، علامة «انبعت للأهل» من الشيت، والنسخة الاحتياطية
import asyncio,datetime
exec(open('test_screens.py').read().split('\nasync def go')[0])
X="""(()=>{const R=window.google.script.run;window.__of=[];
R.officeAdmin=function(t,a,p){const g=R.__ok;__of.push(a+':'+JSON.stringify(p));setTimeout(()=>{
 if(a==='missing')g({ok:true,data:{today:'',cases:[{id:'B-3',ptName:'أبو سامي',staffId:'s1',startDate:'2026-01-01',endDate:'',pkgLabel:'',notes:''},{id:'B-9',ptName:'حالة عطلة',staffId:'s1',startDate:'2026-01-01',endDate:'2030-01-01',pkgLabel:'شهر — التواريخ: 2026-01-01',notes:''}]}});
 else if(a==='sentList')g({ok:true,data:p.caseId==='B-1'?['2']:[]});
 else if(a==='sentSet')g({ok:true,data:true});
 else if(a==='backupInfo')g({ok:true,data:{on:true,count:3,last:'2026-12-25 03:00'}});
 else if(a==='backupNow')g({ok:true,data:{on:true,count:4,last:'2026-12-28 12:00'}});
 else g({ok:true,data:{month:p.month,items:[],total:15}})},30)};
R.expAdmin=function(t,a,p){const g=R.__ok;setTimeout(()=>g({ok:true,data:{month:p.month,items:[],total:15}}),30)};
const w=R.withSuccessHandler;R.withSuccessHandler=function(f){R.__ok=f;return w.call(this,f)}})()"""
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");ok=True;E=[]
    def t(n,c,x=''):
      nonlocal ok;ok&=bool(c);print('✅' if c else '❌',n,x)
    for mode,hour in (('ready',21),('ready',10),('soon',21)):
      x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page()
      g.on('pageerror',lambda e:E.append(str(e)))
      now=datetime.datetime.now();await g.clock.install(time=now.replace(hour=hour,minute=5));await g.clock.resume()
      await g.add_init_script(M)
      if mode=='ready': await g.add_init_script(X)
      await g.goto(PAGE);await g.wait_for_timeout(1200)
      box=await g.inner_text('#missBox')
      if mode=='soon':
        t('بدون الخطوة: ما في تنبيه ولا خطأ',box.strip()=='')
        await g.evaluate("go('settings')");await g.wait_for_timeout(700);t('الإعدادات: ناقصها خطوة','ناقصها خطوة' in await g.inner_text('#bkI'))
        await x.close();continue
      if hour==10:
        t('الصبح ما في تنبيه',box.strip()=='');await x.close();continue
      t('المسا: تنبيه بحالة وحدة (يوم العطلة مش محسوب)','تقرير اليوم لسا ما وصل' in box and '1' in box,box.replace('\n',' '))
      await g.click('#missBox [data-g]');await g.wait_for_timeout(200)
      t('بيفتح اسم الحالة','أبو سامي' in await g.inner_text('#missBox') and 'حالة عطلة' not in await g.inner_text('#missBox'))
      await g.screenshot(path='of_dash.png')
      await g.click('[data-mq="B-3"]');await g.wait_for_timeout(700)
      t('الكبسة بتفتح تذكير الطاقم','لسا ما وصل' in await g.inner_text('.modal'))
      await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
      await g.click('#msum');await g.wait_for_timeout(300);txt=await g.input_value('#wt')
      t('ملخص الشهر فيه المصاريف والصافي','مصاريف المكتب: 15' in txt and 'صافي الشهر' in txt and 'دخل الشهر' in txt,txt.split('\n')[:3])
      t('الملخص بدون رقم',await g.input_value('#wp')=='')
      await g.screenshot(path='of_sum.png');await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
      await g.evaluate("S.caseTab='rep';go('case','B-1')");await g.wait_for_timeout(900)
      t('علامة مهند من الشيت بتبيّن','انفتح بالواتساب ✓' in await g.inner_text('#tc'))
      bt=await g.query_selector_all('[data-day]');await bt[1].click();await g.wait_for_timeout(200)
      async with x.expect_page() as pg: await g.click('#wgo')
      await (await pg.value).close();await g.wait_for_timeout(300)
      t('الإرسال بيسجّل بالشيت',await g.evaluate("__of.some(s=>s.startsWith('sentSet:')&&s.includes('B-1'))"),await g.evaluate("__of.filter(s=>s.startsWith('sentSet'))"))
      await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('settings')");await g.wait_for_timeout(700)
      t('الإعدادات: النسخة الأسبوعية','كل جمعة' in await g.inner_text('#bkI') and '3 نسخ' in await g.inner_text('#bkI'))
      await g.click('#bkN');await g.wait_for_timeout(400);t('نسخة هلأ','4 نسخ' in await g.inner_text('#bkI'))
      await g.evaluate("document.querySelector('#bkI').scrollIntoView({block:'center'})");await g.screenshot(path='of_set.png')
      ow=await g.evaluate("document.documentElement.scrollWidth>innerWidth");t('ما في عرض زايد',not ow)
      await x.close()
    t('بدون أخطاء',not E,E);print('النتيجة:','كله نجح' if ok else 'في فشل');await b.close()
from playwright.async_api import async_playwright
asyncio.run(go())
