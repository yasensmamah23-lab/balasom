import os,asyncio,json
# صفحة الأهل وصفحة الطاقم: رابط التسجيل ?inv=
AHL='file://'+os.path.abspath(os.environ.get('AHL','ahl/index.html')); TQ='file://'+os.path.abspath(os.environ.get('TQ','taqm/index.html'))
M="""window.__c=[];window.__mock=(fn,a)=>{__c.push([fn,a]);return new Promise(r=>setTimeout(()=>{
 const good=a[0]==='GOODCODE';
 if(fn==='familyInvite')return r(good?{ok:true,data:{name:'أبو',nid:'******2345'}}:{ok:false,error:'الرابط خلص أو مش صحيح'});
 if(fn==='familySetPw')return r(a[1].length<6?{ok:false,error:'قصيرة'}:{ok:true,token:'FT'});
 if(fn==='familyGet')return r({ok:true,data:{pt:{name:'أبو خالد'},fin:{total:1,paid:1,remaining:0,due:[],payments:[]},reports:[]}});
 if(fn==='staffInvite')return r(good?{ok:true,data:{name:'سامر',phone:'0791111111'}}:{ok:false,error:'الرابط خلص أو مش صحيح'});
 if(fn==='staffSetPin')return r({ok:true,token:'ST'});
 if(fn==='staffGet')return r({ok:true,data:{me:{name:'سامر',type:'مرافق'},office:'0789188998',today:'2026-12-26',cases:[]}});
 r({ok:true})},30))}"""
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');E=[]
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    g=await x.new_page();g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M)
    await g.goto(AHL+'?inv=GOODCODE');await g.wait_for_selector('#p1');t=await g.inner_text('#app')
    ok('اختاروا كلمة سر' in t and '******2345' in t,'الأهل: الرابط بيفتح صفحة اختيار كلمة السر');await g.screenshot(path='i1.png')
    await g.fill('#p1','Zarqa2026');await g.fill('#p2','Zarqa2025');await g.click('#go');await g.wait_for_selector('.err');ok('مش زي بعض' in await g.inner_text('.err'),'الأهل: الكلمتين لازم يتطابقوا')
    await g.fill('#p1','Zarqa2026');await g.fill('#p2','Zarqa2026');await g.click('#go');await g.wait_for_timeout(500)
    ok(await g.evaluate("localStorage.getItem('fam')")=='FT' and 'أبو خالد' in await g.inner_text('#app') and 'inv' not in g.url,'الأهل: بعد الحفظ دخلوا فوراً والرابط انمسح من العنوان')
    ok(await g.evaluate("__c.some(x=>x[0]==='familySetPw'&&x[1][0]==='GOODCODE'&&x[1][1]==='Zarqa2026')"),'الأهل: انبعتت كلمة السر مع الكود')
    await g.evaluate("localStorage.clear()");await g.goto(AHL+'?inv=BAD');await g.wait_for_selector('#nid');ok('خلص' in await g.inner_text('#app'),'الأهل: رابط خربان بيرجع لشاشة الدخول مع رسالة')
    g=await x.new_page();g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M)
    await g.goto(TQ+'?inv=GOODCODE');await g.wait_for_selector('#p1');t=await g.inner_text('#app');ok('اختار رمز' in t and '0791111111' in t and 'سامر' in t,'الطاقم: صفحة اختيار الرمز');await g.screenshot(path='i2.png')
    await g.fill('#p1','٥٨٢٩٣٤');await g.fill('#p2','582934');await g.click('#go');await g.wait_for_timeout(600)
    ok(await g.evaluate("localStorage.getItem('tqm')")=='ST' and await g.evaluate("__c.some(x=>x[0]==='staffSetPin'&&x[1][1]==='582934')"),'الطاقم: الرمز (حتى بالأرقام العربية) انحفظ ودخل')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
