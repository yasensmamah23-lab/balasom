# فحص تبويب المتابعة: اتصال الرضا والشكاوى (ما بينسجّلوا فاضيين ولا مرتين)
import os
src=open('test_screens.py').read().split('\nasync def go')[0]; exec(src)
for i in C: C[i]['complaints']=[dict(id='k1',date=T,status='مفتوحة',source='اتصال',text='تأخير بالوصول',action='')]
R=[];ok=lambda c,t:(R.append(c),print(('✅ ' if c else '❌ ')+t))
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)))
    m=M.replace(M[M.index('const D='):M.index(';let ok;')],'const D=%s,C=%s'%(json.dumps(D),json.dumps(C)))
    await g.add_init_script(m);await g.goto(PAGE);await g.wait_for_timeout(700)
    await g.evaluate("S.caseTab='fu';go('case','B-1')");await g.wait_for_timeout(500)
    cnt=lambda a:g.evaluate(f"__calls.filter(x=>x==='{a}').length")
    # اتصال فاضي
    await g.click('#addc');await g.wait_for_timeout(200);await g.click('#ksv');await g.wait_for_timeout(200)
    ok(await cnt('addCall')==0,'اتصال فاضي ما بينحفظ')
    await g.click('#kr button[data-r="5"]');await g.evaluate("const b=document.querySelector('#ksv');b.click();b.click()");await g.wait_for_timeout(400)
    ok(await cnt('addCall')==1,'كبستين على حفظ الاتصال = تسجيل واحد')
    await g.wait_for_timeout(400)
    # شكوى فاضية
    await g.click('#addk');await g.wait_for_timeout(200);await g.click('#csv');await g.wait_for_timeout(200)
    ok(await cnt('addComplaint')==0,'شكوى فاضية ما بتنحفظ')
    await g.fill('#ct','الممرض تأخر');await g.screenshot(path='fu0.png')
    await g.evaluate("const b=document.querySelector('#csv');b.click();b.click()");await g.wait_for_timeout(400)
    ok(await cnt('addComplaint')==1,'كبستين على حفظ الشكوى = تسجيل واحد')
    await g.wait_for_timeout(400)
    # تسكير بدون إجراء: بيسأل
    D2=[];g.once('dialog',lambda d:(D2.append(d.message),asyncio.ensure_future(d.dismiss())))
    await g.click('button[data-k="k1"]');await g.wait_for_timeout(200);await g.click('#usv');await g.wait_for_timeout(300)
    ok(len(D2)==1 and await cnt('updateComplaint')==0,'تسكير شكوى بدون «شو عملنا» بيسأل، ولا = ما بينحفظ')
    g.once('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await g.click('#usv');await g.wait_for_timeout(400)
    ok(await cnt('updateComplaint')==1,'وإذا وافق بينحفظ')
    await g.wait_for_timeout(400)
    await g.click('button[data-k="k1"]');await g.wait_for_timeout(200);await g.fill('#ua','اتصلنا واعتذرنا')
    D3=[];g.once('dialog',lambda d:(D3.append(1),asyncio.ensure_future(d.accept())))
    await g.click('#usv');await g.wait_for_timeout(400)
    ok(not D3 and await cnt('updateComplaint')==2,'مع «شو عملنا» بينحفظ بدون سؤال')
    await g.wait_for_timeout(400);await g.screenshot(path='fu1.png')
    ok(not E,'بدون أخطاء '+str(E));await b.close()
asyncio.run(go())
print('النتيجة:','كله نجح' if all(R) else 'في فشل')
