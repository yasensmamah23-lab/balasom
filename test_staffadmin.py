import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص بطاقة «صفحة الطاقم» بصفحة الشخص، وبطاقة «ملاحظة للمرافق» بالحالة، ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("api(t,a,p){","""staffAdmin(t,a,p){const g=ok;__tq.push([a,p]);setTimeout(()=>{let d=true;if(a==='invite'){__T[p.staffId]={phone:'0791111111',active:'نعم',hasPin:false};d={phone:'0791111111',code:'ab12'.repeat(16)}}if(a==='off'&&__T[p.staffId])__T[p.staffId].active='لا';if(a==='get')d=__T[p.staffId]||null;if(a==='noteSet')__N[p.caseId]=p.note;if(a==='noteGet')d=__N[p.caseId]||'';g({ok:true,data:d})},30)},famAdmin(t,a,p){const g=ok;setTimeout(()=>g({ok:true,data:null}),30)},api(t,a,p){if(a==='getStaff'){const g=ok;setTimeout(()=>g({ok:true,data:{s:{id:'s1',name:'سامر',type:'مرافق',area:'عمان',phone:'0791111111',active:'نعم'},cases:[],payouts:[],repl:[]}}),30);return}""")
M="window.__tq=[];window.__T={};window.__N={};"+M
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.evaluate("go('staffOne','s1')");await g.wait_for_selector('#tqNew');t=await g.inner_text('#tqBox')
    ok('فعّل' in t,'شخص جديد: زر «فعّل صفحته»');await g.screenshot(path='t0.png',full_page=True)
    await g.click('#tqNew');await g.wait_for_selector('#tph');ok(await g.query_selector('#tpin') is None,'ما في رمز بالنظام: هو بيختاره')
    ok(await g.input_value('#tph')=='0791111111','رقمه معبّى من الطاقم');await g.screenshot(path='t1.png')
    await g.click('#tgo');await g.wait_for_selector('#wt');await g.wait_for_timeout(200)
    s=await g.evaluate("__tq.find(x=>x[0]==='invite')[1]");ok(s['staffId']=='s1' and 'pin' not in s,'انبعت للسيرفر «رابط تسجيل» بدون رمز')
    msg=await g.input_value('#wt');print(msg);ok('balsamalshifa.com/taqm?inv='+'ab12'*16 in msg and '0791111111' in msg,'رسالة الواتساب فيها رابط التسجيل ورقمه')
    ok('عائل' not in msg and 'سعر' not in msg,'الرسالة ما فيها أسعار')
    href=await g.get_attribute('#wgo','href');ok(href.startswith('https://wa.me/9627'),'رابط الواتساب لرقم المرافق');await g.screenshot(path='t2.png')
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(m=>m.remove())");await g.wait_for_timeout(250)
    t=await g.inner_text('#tqBox');ok('بانتظار التسجيل' in t and 'وقّف' in t,'بعد الإرسال: بانتظار التسجيل')
    await g.evaluate("__T['s1'].hasPin=true;go('staffOne','s1')");await g.wait_for_timeout(800);t=await g.inner_text('#tqBox');ok('مفعّلة' in t and 'رابط رمز جديد' in t and 'رقم الأهل' in t,'بعد ما اختار: مفعّلة')
    await g.click('#tqOff');await g.wait_for_timeout(300);t=await g.inner_text('#tqBox');ok('موقّفة' in t,'وقّف الدخول')
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    # ملاحظة للمرافق بالحالة
    await g.evaluate("go('case','B-1')");await g.wait_for_selector('#tqNe');t=await g.inner_text('#tqNote');ok('اكتب' in t,'الحالة: بطاقة «ملاحظة للمرافق» فاضية')
    await g.click('#tqNe');await g.wait_for_selector('#tqNt');await g.fill('#tqNt','انتبه للسكر قبل الأكل');await g.screenshot(path='t4.png')
    await g.click('#tqNs');await g.wait_for_timeout(500);t=await g.inner_text('#tqNote');ok('انتبه للسكر' in t and 'تعديل' in t,'الملاحظة انحفظت وبتطلع')
    ok(await g.evaluate("__tq.some(x=>x[0]==='noteSet'&&x[1].caseId==='B-1')"),'انبعتت للسيرفر للحالة الصح');await g.screenshot(path='t5.png',full_page=True)
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
