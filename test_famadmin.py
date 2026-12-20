import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص بطاقة «صفحة الأهل» بالحالة ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("api(t,a,p){","""famAdmin(t,a,p){const g=ok;__fam.push([a,p]);setTimeout(()=>{if(a==='set'){__F[p.caseId]={nid:p.nid,active:'نعم',hasPw:true}}if(a==='off'&&__F[p.caseId])__F[p.caseId].active='لا';g({ok:true,data:a==='get'?(__F[p.caseId]||null):true})},30)},api(t,a,p){""")
M="window.__fam=[];window.__F={};"+M
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.evaluate("go('case','B-1')");await g.wait_for_selector('#famNew');t=await g.inner_text('#famBox');print(t)
    ok('فعّل' in t,'حالة جديدة: زر واحد «فعّل»');await g.screenshot(path='a0.png',full_page=True)
    await g.click('#famNew');await g.wait_for_selector('#fnid');pw=await g.inner_text('#fpw');ok(len(pw)==6 and pw.isdigit(),'كلمة سر 6 أرقام انعملت لحالها: '+pw)
    await g.click('#fre');pw2=await g.inner_text('#fpw');ok(pw2!=pw,'غيّرها بتعمل وحدة جديدة')
    await g.fill('#fnid','123');await g.click('#fgo');ok('10 أرقام' in await g.inner_text('#ferr'),'رقم ناقص بيطلع تنبيه');await g.screenshot(path='a1.png')
    await g.fill('#fnid','٩٤٨١٠١٢٣٤٥');await g.click('#fgo');await g.wait_for_selector('#wt');await g.wait_for_timeout(200)
    s=await g.evaluate("__fam.find(x=>x[0]==='set')[1]");ok(s['nid']=='9481012345' and s['pw']==pw2 and s['caseId']=='B-1','انبعت للسيرفر: رقم بأرقام عادية وكلمة السر')
    msg=await g.input_value('#wt');print(msg);ok('balsamalshifa.com/ahl' in msg and pw2 in msg and '9481012345' in msg,'رسالة الواتساب فيها الرابط والرقم وكلمة السر')
    href=await g.get_attribute('#wgo','href');ok(href.startswith('https://wa.me/9627'),'رابط الواتساب لرقم صاحب الطلب');await g.screenshot(path='a2.png')
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(m=>m.remove())");await g.wait_for_timeout(200)
    t=await g.inner_text('#famBox');print(t);ok('مفعّلة' in t and 'وقّف' in t,'بعد الحفظ: مفعّلة + زرين');await g.screenshot(path='a3.png',full_page=True)
    await g.click('#famOff');await g.wait_for_timeout(300);t=await g.inner_text('#famBox');ok('موقّفة' in t and 'فعّل' in t,'وقّف الدخول');
    st=await g.evaluate("JSON.stringify(Object.assign({},localStorage))");ok(pw2 not in st,'كلمة السر مش محفوظة على الجهاز')
    ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok(ov==0,'ما في عرض زايد')
    await g.evaluate("go('case','B-2')");await g.wait_for_selector('#famNew');ok(True,'حالة ثانية بتحمّل بطاقتها')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
