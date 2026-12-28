import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
# فحص المنطقة (محافظة/حي/شارع) وملف العقد بنموذج الحالة، ببيانات وهمية
src=open('test_screens.py').read().split('SM="""')[0]
exec('\n'.join(l for l in src.split('\n') if not l.startswith('M=')))
D['uploadFile']={'id':'f-ctr-1'};D['saveCase']={'id':'B-1'}
MLINE=[l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0]
def mk():
  g={'D':D,'C':C,'json':json}; exec(MLINE,g); return g['M'].replace("api(t,a,p){","api(t,a,p){(window.__P=window.__P||[]).push([a,p]);")
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");ok=lambda c,t:print(('✅ ' if c else '❌ ')+t);E=[]
    async def pg():
      x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page()
      g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
      await g.add_init_script(mk());await g.goto(PAGE);await g.wait_for_timeout(700);return g
    async def edit(area,link=''):
      C['B-1']['c'].update(ptArea=area,contractLink=link)
      g=await pg();await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_selector('#edit');await g.click('#edit');await g.wait_for_selector('#aGov');await g.wait_for_timeout(200);return g
    g=await edit('الجبيهة')
    ok(await g.input_value('#aGov')=='' and await g.input_value('#aHay')=='الجبيهة','حالة قديمة «الجبيهة»: بالحي، والمحافظة فاضية')
    await g.select_option('#aGov','عمّان');ok(await g.input_value('[data-k=ptArea]')=='عمّان - الجبيهة','اخترت عمّان: «عمّان - الجبيهة»')
    ok('طبربور' in await g.evaluate("[...document.querySelectorAll('#hayL option')].map(o=>o.value).join()"),'اقتراحات أحياء عمّان')
    await g.select_option('#aGov','الزرقاء');ok('حي معصوم' in await g.evaluate("[...document.querySelectorAll('#hayL option')].map(o=>o.value).join()"),'غيّرت للزرقاء: أحياء الزرقاء')
    await g.fill('#aHay','حي معصوم');await g.fill('#aSt','شارع الملك طلال');ok(await g.input_value('[data-k=ptArea]')=='الزرقاء - حي معصوم - شارع الملك طلال','المحافظة والحي والشارع')
    await g.evaluate("document.getElementById('areaBox').scrollIntoView({block:'center'})");await g.screenshot(path='ar0.png')
    await g.set_input_files('#cfile',files=[{'name':'عقد.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4 test'}]);await g.wait_for_timeout(600)
    ok(await g.input_value('[data-k=contractLink]')=='f-ctr-1' and 'انرفع' in await g.inner_text('#cok'),'ملف العقد انرفع وانحفظ رقمه')
    await g.evaluate("document.getElementById('cpick').scrollIntoView({block:'center'})");await g.screenshot(path='ar1.png')
    ok(await g.evaluate("!document.getElementById('idf').offsetParent && !!document.getElementById('idpick').offsetParent && document.getElementById('idpick').classList.contains('btn')"),'صورة الهوية: زر «اختار صورة» بشكل الأزرار، بدون Choose File')
    await g.set_input_files('#idf',files=[{'name':'هوية.png','mimeType':'image/png','buffer':__import__('base64').b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')}]);await g.wait_for_timeout(600)
    ok('انرفعت' in await g.inner_text('#idok') and 'بدّل' in await g.inner_text('#idpick'),'صورة الهوية انرفعت والزر صار «بدّل الصورة»')
    await g.evaluate("document.getElementById('idpick').scrollIntoView({block:'center'})");await g.screenshot(path='ar2.png')
    await g.evaluate("__P.length=0");await g.click('#save');await g.wait_for_timeout(600)
    c=(await g.evaluate("__P.filter(x=>x[0]==='saveCase').map(x=>x[1])[0]"))['c']
    ok(c['ptArea']=='الزرقاء - حي معصوم - شارع الملك طلال' and c['contractLink']=='f-ctr-1','الحفظ بيبعت المنطقة والعقد')
    ok(c.get('ptIdFile')=='f-ctr-1','الحفظ بيبعت صورة الهوية')
    g=await edit('الزرقاء - حي معصوم - شارع الملك طلال','f-ctr-1')
    ok(await g.input_value('#aGov')=='الزرقاء' and await g.input_value('#aHay')=='حي معصوم' and await g.input_value('#aSt')=='شارع الملك طلال','بالتعديل بترجع الثلاث خانات')
    ok('مرفوع' in await g.inner_text('#cok'),'العقد المرفوع مبيّن')
    await g.click('#cancel');await g.wait_for_timeout(300)
    g=await pg();await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_timeout(500)
    ok(await g.query_selector('#vctr') is not None,'بالملخص زر «فتح العقد»')
    C['B-1']['c']['contractLink']='https://example.com/a.pdf';g=await pg();await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_timeout(500)
    ok(await g.query_selector('a[href="https://example.com/a.pdf"]') is not None,'رابط عقد قديم لسا بيفتح')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
