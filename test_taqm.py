import os,asyncio,json
# فحص صفحة الطاقم (taqm/index.html) ببيانات وهمية: TQ=/path/to/taqm/index.html python3 test_taqm.py
PAGE='file://'+os.path.abspath(os.environ.get('TQ','taqm/index.html'))
DATA=dict(me=dict(name='سامر الكامل',type='مرافق'),office='0789188998',today='2026-12-20',cases=[
 dict(id='B1001',status='شغّال',name='الحاج أبو خالد',gender='ذكر',age='78',diagnosis='جلطة',chronic='سكري وضغط',meds='انسولين صبح ومسا',allergy='بنسلين',mobility='بمساعدة',devices='كرسي',area='خلدا',address='شارع الملكة رانيا، عمارة 12، الطابق 2',location='https://maps.google.com/?q=31.99,35.85',homeNotes='الجرس الثاني',shift='شفت 12 ساعات',startDate='2026-12-01',endDate='2026-12-30',note='انتبه للسكر قبل الأكل',reports=[dict(date='2026-12-19',items=[['الضغط (مثال 120/80)','120/80'],['التقييم العام','مستقر']])]),
 dict(id='B1009',status='مؤكد',name='الحجّة أم علي',gender='أنثى',age='85',diagnosis='',chronic='',meds='',allergy='',mobility='',devices='',area='عبدون',address='',location='javascript:alert(1)',homeNotes='',shift='مقيم 24 ساعة',startDate='2026-12-21',endDate='',note='',reports=[])])
M="""window.__calls=[];window.__D=%s;window.__mock=(fn,a)=>new Promise(r=>setTimeout(()=>{__calls.push([fn,a]);
 if(fn==='staffLogin')return r(a[0]==='0790000001'&&a[1]==='482913'?{ok:true,token:'TOK'}:{ok:false,error:'الرقم أو الرمز غلط'});
 if(fn==='staffGet')return r(a[0]==='TOK'||a[0]==='TOK2'?{ok:true,data:__D}:{ok:false,auth:true,error:'خلصت الجلسة، ادخل من جديد'});
 if(fn==='staffReport'){if(!a[2].agree)return r({ok:false,error:'لازم توافق على الإقرار'});const c=__D.cases.find(x=>x.id===a[1]);c.reports.unshift({date:a[2].date,items:Object.keys(a[2]).filter(k=>k!=='date'&&k!=='agree'&&a[2][k]).map(k=>[k,a[2][k]])});return r({ok:true,data:true})}
 if(fn==='staffChangePin')return r(a[1]==='482913'?{ok:true,token:'TOK2'}:{ok:false,error:'الرمز القديم غلط'});
 if(fn==='staffLogout')return r({ok:true});
},40));"""%json.dumps(DATA,ensure_ascii=False)
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(300)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.wait_for_selector('#ph');await g.screenshot(path='q0.png')
    await g.fill('#ph','٠٧٩٠٠٠٠٠٠١');await g.fill('#pin','111111');await g.click('#go');await g.wait_for_selector('.err');ok('غلط' in await g.inner_text('.err'),'رمز غلط بيطلع تنبيه')
    await g.fill('#ph','٠٧٩٠٠٠٠٠٠١');await g.fill('#pin','٤٨٢٩١٣');await g.click('#go');await g.wait_for_selector('[data-c]')
    ok(await g.evaluate("__calls.some(c=>c[0]==='staffLogin'&&c[1][0]==='0790000001'&&c[1][1]==='482913')"),'الأرقام العربية بتتحوّل قبل ما تنبعت')
    t=await g.inner_text('#app');ok('أهلاً سامر' in t and 'تقرير اليوم ناقص' in t,'حالتين: قائمة، وكل حالة عليها «تقرير اليوم ناقص»');await g.screenshot(path='q1.png',full_page=True)
    await g.click('[data-c="B1001"]');await g.wait_for_selector('#send')
    t=await g.inner_text('#app');ok('انتبه للسكر' in t and 'تقرير اليوم' in t,'الحالة بتفتح على «تقرير اليوم» وملاحظة الإدارة فوق');await g.screenshot(path='q2.png',full_page=True)
    await g.click('#send');ok('الوضع العام' in await g.inner_text('#rerr'),'بدون الوضع العام: تنبيه')
    await g.select_option('[data-k="التقييم العام"]','مستقر');await g.fill('[data-k="الضغط (مثال 120/80)"]','١٢٠/٨٠');await g.select_option('[data-k="الأكل والشرب"]','أكل شوي');await g.fill('[data-k="ملاحظات"]','نام منيح')
    await g.click('#send');ok('الإقرار' in await g.inner_text('#rerr'),'بدون الإقرار: تنبيه')
    await g.check('#agree');await g.click('#send');await g.wait_for_selector('.okbox')
    s=await g.evaluate("JSON.stringify(__calls.find(c=>c[0]==='staffReport'))");ok('B1001' in s and '120/80' in s and 'أكل شوي' in s and '"agree":true' in s,'التقرير انبعت للحالة الصح بالقيم')
    ok('وصل' in await g.inner_text('.okbox'),'بعد الإرسال: «تقرير اليوم وصل»');await g.screenshot(path='q3.png')
    await g.click('[data-t="pt"]');t=await g.inner_text('#tc');ok('بنسلين' in t and 'خلدا' in t and 'شفت 12' in t and 'الخريطة' in t,'تبويب المريض: الحساسية والعنوان والدوام والخريطة');await g.screenshot(path='q4.png',full_page=True)
    ok('0791' not in t and 'سعر' not in t and 'دفع' not in t,'ما في رقم أهل ولا أسعار')
    await g.click('[data-t="old"]');t=await g.inner_text('#tc');ok('20/12' in t and '19/12' in t,'تقاريري: الجديد والقديم')
    await g.click('#bk');await g.wait_for_selector('[data-c]');t=await g.inner_text('#app');ok('✓ تقرير اليوم' in t and 'ناقص' in t,'القائمة: الأولى ✓ والثانية ناقصة')
    await g.click('[data-c="B1009"]');await g.wait_for_selector('#send');await g.click('[data-t="pt"]');ok(await g.query_selector('a[href^="javascript"]') is None,'رابط خريطة مش آمن ما بيطلع')
    await g.click('#menu');await g.wait_for_selector('#cp');await g.fill('#op','000000');await g.fill('#np','864209');await g.click('#cp');await g.wait_for_selector('#perr .err');ok('غلط' in await g.inner_text('#perr'),'تغيير الرمز: القديم غلط')
    await g.fill('#op','482913');await g.fill('#np','864209');await g.click('#cp');await g.wait_for_selector('#perr .okbox');ok(await g.evaluate("localStorage.getItem('tqm')")=='TOK2','تغيّر الرمز والجلسة الجديدة انحفظت');await g.screenshot(path='q5.png')
    st=await g.evaluate("JSON.stringify(Object.assign({},localStorage))");ok('482913' not in st and '864209' not in st and 'أبو خالد' not in st,'ما بيتخزّن على الجهاز غير رمز الجلسة')
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    small=await g.evaluate("[...document.querySelectorAll('button,a,input,select')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40).map(e=>e.textContent||e.id)");ok(not small,'كل الأزرار والخانات 40px أو أكثر '+str(small))
    await g.click('#out');await g.wait_for_selector('#ph');ok(await g.evaluate("localStorage.getItem('tqm')") is None,'خروج بيمسح الجلسة')
    # جلسة منتهية بترجع لشاشة الدخول
    await g.evaluate("localStorage.setItem('tqm','OLD')");await g.reload();await g.wait_for_selector('.err');ok('خلصت الجلسة' in await g.inner_text('.err'),'جلسة منتهية: شاشة الدخول مع رسالة')
    # حالة وحدة بتفتح مباشرة
    await g.evaluate("__D.cases=__D.cases.slice(0,1);localStorage.setItem('tqm','TOK')");await g.evaluate("load()");await g.wait_for_selector('.tabs');ok(await g.query_selector('#bk') is None,'حالة وحدة: بتفتح مباشرة بدون قائمة')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
