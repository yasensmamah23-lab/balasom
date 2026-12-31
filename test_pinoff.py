# الرمز السريع موقّف مؤقتاً (PIN_ON=false): ما بيطلع، وكلمة السر بتضل مطلوبة، والرمز القديم بيضل محفوظ. SYS=… python3 test_pinoff.py
src=open('test_pin.py').read().split('from playwright')[0]; exec(src)
from playwright.async_api import async_playwright
R=[]
def ok(c,t,x=''): R.append(bool(c));print(('✅ ' if c else '❌ ')+t,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M0);await g.goto(HPAGE);await g.wait_for_timeout(900)
    lock=lambda: g.query_selector('#lock')
    ok(not await lock() and 'أهلاً' in await g.inner_text('#app'),'بدون رمز محفوظ: بيفتح دغري')
    await g.evaluate("localStorage.setItem('pin',JSON.stringify({s:'a',h:'b'}))");await g.reload();await g.wait_for_timeout(900)
    ok(not await lock() and 'أهلاً' in await g.inner_text('#app'),'مع رمز قديم محفوظ: بيفتح دغري')
    H="Object.defineProperty(document,'hidden',{configurable:true,get:()=>%s});document.dispatchEvent(new Event('visibilitychange'))"
    await g.evaluate(H%'true');await g.evaluate("PIN_HID=Date.now()-60*60000");await g.evaluate(H%'false');await g.wait_for_timeout(300)
    ok(not await lock(),'بعد ساعة بالخلفية: ما بيقفل')
    ok(await g.evaluate("localStorage.getItem('pin')")=='{"s":"a","h":"b"}','الرمز القديم ضل محفوظ لما نرجّعه')
    await g.evaluate("logoutLocal()");ok(await g.is_visible('#lp') and not await lock(),'بعد الخروج: كلمة السر لسا مطلوبة')
    ok(not E,'بدون أخطاء',E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go());exit(0 if all(R) else 1)
