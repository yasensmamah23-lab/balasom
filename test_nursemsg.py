import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص رسالة «تفاصيل للممرض»: مختصرة إذا عنده صفحة الطاقم، كاملة بدون رقم الأهل إذا لا
src=open('test_screens.py').read().split('SM="""')[0]; exec(src)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
M=M.replace("api(t,a,p){","""staffAdmin(t,a,p){const g=ok;setTimeout(()=>g({ok:true,data:a==='get'?(window.__ON?{phone:'0791111111',active:'نعم',hasPin:true}:null):(a==='noteGet'?'':true)}),30)},famAdmin(t,a,p){const g=ok;setTimeout(()=>g({ok:true,data:null}),30)},api(t,a,p){""")
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700)
    ok=lambda c,t:print(('✅ ' if c else '❌ ')+t)
    await g.evaluate("go('case','B-1')");await g.wait_for_timeout(900)
    c=json.loads(await g.evaluate("JSON.stringify(CUR.c)"))
    await g.evaluate("sendNurse('x')");await g.wait_for_selector('#wt');t=await g.input_value('#wt')
    ok(c.get('reqPhone','') and c['reqPhone'] not in t,'بدون صفحة: رقم الأهل مش بالرسالة')
    ok('0789188998' in t and (not c.get('ptDiagnosis') or c['ptDiagnosis'] in t),'بدون صفحة: التفاصيل الطبية موجودة ورقم المكتب')
    await g.evaluate("document.querySelector('.modal')&&document.querySelectorAll('.modal,.ov,.bg').forEach(e=>e.remove());window.__ON=true;sendNurse('y')");await g.wait_for_timeout(500)
    t=await g.evaluate("[...document.querySelectorAll('#wt')].pop().value")
    ok('balsamalshifa.com/taqm' in t,'عنده صفحة: الرسالة فيها رابط صفحته')
    ok(c['reqPhone'] not in t and (not c.get('ptDiagnosis') or c['ptDiagnosis'] not in t) and (not c.get('ptMeds') or c['ptMeds'] not in t),'عنده صفحة: ما فيها تشخيص ولا أدوية ولا رقم الأهل')
    print(t)
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
