import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص الخصوصية: ستارة لما التطبيق بالخلفية، وما في بيانات مرضى على الجهاز (بيانات وهمية)
exec(open('test_screens.py').read().split('\nasync def go')[0].split('SM="""')[0])
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
import asyncio
from playwright.async_api import async_playwright
R=[]
def ok(c,t,x=''): R.append(c);print(('✅ ' if c else '❌ ')+t,x)
HIDE="Object.defineProperty(document,'hidden',{configurable:true,get:()=>%s});document.dispatchEvent(new Event('visibilitychange'))"
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(900)
    await g.evaluate("S.caseTab='pt';go('case','B-1')");await g.wait_for_timeout(700)
    ok(not await g.is_visible('#veil'),'عادي: ما في ستارة')
    await g.evaluate(HIDE%'true');await g.wait_for_timeout(100)
    ok(await g.is_visible('#veil'),'بالخلفية: الستارة مغطية الشاشة')
    await g.screenshot(path='pv0.png')
    ok(await g.evaluate("(()=>{const r=document.getElementById('veil').getBoundingClientRect();return r.width>=innerWidth&&r.height>=innerHeight})()"),'الستارة على كل الشاشة')
    await g.evaluate(HIDE%'false');await g.wait_for_timeout(300)
    ok(not await g.is_visible('#veil') and 'أبو خالد' in await g.inner_text('#app'),'رجع: الستارة راحت والشاشة زي ما هي')
    keys=await g.evaluate("Object.keys(localStorage).map(k=>k+'='+localStorage.getItem(k).length)")
    ok(all(k.split('=')[0] in('bt','app','pin','pinTry') or k.startswith('sent:') for k in keys),'الجهاز: رمز الدخول وعلامات بس',keys)
    dump=await g.evaluate("JSON.stringify(localStorage)+JSON.stringify(sessionStorage)")
    ok('أبو خالد' not in dump and '0790000000' not in dump and 'جلطة' not in dump,'ما في اسم ولا رقم ولا تشخيص محفوظ على الجهاز')
    ok(await g.evaluate("document.querySelector('meta[name=referrer]').content")=='no-referrer','الروابط ما بتبعت عنوان النظام')
    ok(not E,'بدون أخطاء',E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
