import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص الرمز السريع (بيانات وهمية)
exec(open('test_screens.py').read().split('SM="""')[0])
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M0=M.replace("if(!localStorage.getItem('pin'))","if(!sessionStorage.getItem('keep')&&false)")   # بدون رمز محفوظ
M0="window.__manualPin=1;"+M0
import asyncio,threading,http.server,functools
# الرمز بينحفظ بـlocalStorage، وكروم على file:// أحياناً بيضيّعه مع reload، فبنفتح الصفحة من سيرفر محلي
_SYSP=os.path.abspath(os.environ.get('SYS','index.html'));_ROOT=os.path.dirname(os.path.dirname(_SYSP))
_H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=_ROOT);_H.log_message=lambda *a:None
_srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),_H);threading.Thread(target=_srv.serve_forever,daemon=True).start()
HPAGE='http://127.0.0.1:%d/%s/%s'%(_srv.server_port,os.path.basename(os.path.dirname(_SYSP)),os.path.basename(_SYSP))
from playwright.async_api import async_playwright
R=[]
def ok(c,t,x=''): R.append(c);print(('✅ ' if c else '❌ ')+t,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M0);await g.goto(HPAGE);await g.wait_for_timeout(800)
    async def typ(code):
      for d in code: await g.click(f'#lock .pad button[data-d="{d}"]')
      await g.wait_for_timeout(250)
    calls=lambda: g.evaluate("__calls.length")
    ok(await g.is_visible('#lock') and 'اختار رمز' in await g.inner_text('#lock'),'أول مرة: بيطلب يختار رمز')
    ok(await calls()==0,'قبل الرمز ما في ولا طلب بيانات')
    await g.screenshot(path='pn0.png')
    await typ('1111');ok('سهل' in await g.inner_text('#lock'),'رمز سهل مرفوض')
    await typ('2580');await typ('2581');ok('مش نفس' in await g.inner_text('#lock'),'التأكيد غلط: من جديد')
    await typ('2580');await typ('2580');await g.wait_for_timeout(800)
    ok(not await g.query_selector('#lock') and await calls()>0,'انحفظ والنظام فتح')
    st=await g.evaluate("localStorage.getItem('pin')");ok('2580' not in st,'الرمز نفسه مش محفوظ، بصمته بس')
    await g.reload();await g.wait_for_timeout(800)
    ok(await g.is_visible('#lock') and 'ادخل الرمز' in await g.inner_text('#lock') and await calls()==0,'فتح من جديد: بيطلب الرمز قبل أي بيانات')
    await g.screenshot(path='pn1.png')
    await typ('9999');ok('ضايلك 4' in await g.inner_text('#lock'),'غلط: بيقول كم ضايل')
    await typ('2580');await g.wait_for_timeout(800);ok(not await g.query_selector('#lock') and 'أهلاً' in await g.inner_text('#app'),'الرمز الصح بيفتح')
    # خلفية أقل من 5 دقايق: ما بيقفل. أكثر: بيقفل
    H="Object.defineProperty(document,'hidden',{configurable:true,get:()=>%s});document.dispatchEvent(new Event('visibilitychange'))"
    await g.evaluate(H%'true');await g.evaluate(H%'false');await g.wait_for_timeout(300)
    ok(not await g.query_selector('#lock'),'رجعة سريعة (زي بعد الواتساب): ما بيقفل')
    await g.evaluate(H%'true');await g.evaluate("PIN_HID=Date.now()-6*60000");await g.evaluate(H%'false');await g.wait_for_timeout(300)
    ok(await g.is_visible('#lock'),'بعد 6 دقايق بالخلفية: بيقفل')
    await typ('2580');await g.wait_for_timeout(300);ok(not await g.query_selector('#lock') and 'أهلاً' in await g.inner_text('#app'),'فتح ورجع لنفس الشاشة')
    # 5 غلط = خروج
    await g.reload();await g.wait_for_timeout(800)
    for i in range(5): await typ('0007')
    await g.wait_for_timeout(500)
    ok(await g.is_visible('#lu') and await g.evaluate("!localStorage.getItem('bt')&&!localStorage.getItem('pin')"),'5 غلط: خروج ولازم كلمة السر')
    # نسيت الرمز
    await g.evaluate("localStorage.setItem('bt','x')");await g.reload();await g.wait_for_timeout(800)
    await typ('3690');await typ('3690');await g.wait_for_timeout(600);await g.reload();await g.wait_for_timeout(800)
    await g.locator('#lf').click(timeout=5000,force=True);await g.wait_for_timeout(400)
    ok(await g.is_visible('#lu') and await g.evaluate("!localStorage.getItem('pin')"),'نسيت الرمز: دخول بكلمة السر')
    ok(await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'ما في عرض زايد')
    ok(not E,'بدون أخطاء',E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
