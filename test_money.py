# فحص الدفعات ودفعات الطاقم: تحذير المبلغ ومنع التسجيل مرتين (بيانات وهمية)
import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
exec(open('test_screens.py').read().split('\nasync def go')[0])
from playwright.async_api import async_playwright
R=[]
def ok(n,c,x=''): R.append(c);print(('✅ ' if c else '❌ ')+n,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[];DL=[]
    g.on('pageerror',lambda e:E.append(str(e)))
    async def dlg(d):
      DL.append(d.message);await (d.accept() if ANS[0] else d.dismiss())
    ANS=[False];g.on('dialog',lambda d:asyncio.ensure_future(dlg(d)))
    await g.add_init_script(M.replace('setTimeout(()=>g(','setTimeout(()=>g(').replace(',30)',',300)'));await g.goto(PAGE);await g.wait_for_timeout(900)
    cnt=lambda a:g.evaluate(f"__calls.filter(x=>x==='{a}').length")
    await g.evaluate("S.caseTab='pay';go('case','B-1')");await g.wait_for_timeout(900)
    await g.click('#addp');await g.wait_for_timeout(300);await g.fill('#pa','');await g.click('#ps');await g.wait_for_timeout(300)
    ok('دفعة بدون مبلغ ما بتنحفظ',await cnt('addPayment')==0 and 'اكتب مبلغ' in await g.inner_text('body'))
    await g.fill('#pa','500');await g.click('#ps');await g.wait_for_timeout(400)
    ok('مبلغ أكبر من الضايل: بيسأل',len(DL)==1 and '275' in DL[0],DL)
    ok('رفض السؤال: ما انحفظ',await cnt('addPayment')==0)
    await g.screenshot(path='m0.png')
    await g.fill('#pa','275');await g.click('#ps');await g.wait_for_timeout(800)
    ok('المبلغ الصح بينحفظ بدون سؤال',await cnt('addPayment')==1 and len(DL)==1)
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.caseTab='team';go('case','B-1')");await g.wait_for_timeout(900)
    await g.click('#addo');await g.wait_for_timeout(300);await g.screenshot(path='m1.png')
    await g.select_option('#os','');await g.click('#osv');await g.wait_for_timeout(300)
    ok('دفعة طاقم بدون اسم ما بتنحفظ',await cnt('addPayout')==0)
    await g.select_option('#os','s1');await g.fill('#oa','400');await g.click('#osv');await g.wait_for_timeout(300)
    ok('دفعة طاقم أكبر من الضايل: بيسأل',len(DL)==2 and '375' in DL[1] and await cnt('addPayout')==0,DL[-1:])
    await g.fill('#oa','375');await g.evaluate("const b=document.querySelector('#osv');b.click();b.click();b.click()");await g.wait_for_timeout(900)
    ok('كبسة مرتين: دفعة طاقم وحدة بس',await cnt('addPayout')==1)
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.caseTab='team';go('case','B-1')");await g.wait_for_timeout(900)
    await g.click('#addl');await g.wait_for_timeout(300);await g.evaluate("const b=document.querySelector('#lsv');b.click();b.click()");await g.wait_for_timeout(900)
    ok('كبسة مرتين: يوم إجازة واحد بس',await cnt('addLeave')==1)
    ok('ما في عرض زايد',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    ok('بدون أخطاء',not E,E);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
