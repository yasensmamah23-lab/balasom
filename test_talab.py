# فحص صفحة «اطلب ممرض» ببيانات وهمية: TALAB=…/talab/index.html python3 test_talab.py
import os,asyncio,json
from playwright.async_api import async_playwright
PAGE='file://'+os.path.abspath(os.environ.get('TALAB','talab/index.html'))
L=[dict(key='a'*16,first='رنا',type='ممرض',fem=True,specialty='',gov='الزرقاء',rating=None,free=True,freeFrom=''),
   dict(key='b'*16,first='سامر',type='مرافق',fem=False,specialty='كبار سن',gov='عمان',rating=4.5,free=False,freeFrom='2027-01-10')]
M="window.__calls=[];window.__mock=(fn,a)=>{__calls.push([fn,a]);return new Promise(r=>setTimeout(()=>r(fn==='marketList'?{ok:true,data:%s}:fn==='marketRequest'?{ok:true,data:{done:true}}:{ok:false}),30))}"%json.dumps(L,ensure_ascii=False)
ok=True
def t(n,c,x=''):
  global ok; ok=ok and bool(c); print(('✅ ' if c else '❌ ')+n,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(400)
    cards=await g.locator('.card.p').count();t('بيطلع الاثنين',cards==2)
    txt=await g.inner_text('#app');t('ما في أرقام بالصفحة',not any(s in txt for s in ['079','078','077']))
    t('المشغول بيقول لإيمتى',('متاح بعد الأحد 10/1' in txt),txt[:0]);t('ممرضة (مؤنث)','ممرضة' in txt)
    await g.screenshot(path=os.environ.get('SHOT','/tmp')+'/talab0.png')
    await g.click('.chip[data-v="مرافق"]');t('فلتر الخدمة',await g.locator('.card.p').count()==1)
    await g.click('.chip[data-v="مرافق"]');await g.select_option('#fx','f');t('فلتر نساء',await g.locator('.card.p').count()==1)
    await g.select_option('#fx','');await g.select_option('#fg','إربد');t('محافظة فاضية: رسالة بدل قائمة فاضية','اطلب ونحنا بنلاقيلك' in await g.inner_text('#app'))
    await g.select_option('#fg','');await g.locator('[data-k]').nth(1).click();await g.wait_for_selector('.sheet')
    t('نوع الخدمة معبّى من الشخص',await g.input_value('#rs')=='مرافق')
    await g.screenshot(path=os.environ.get('SHOT','/tmp')+'/talab1.png')
    await g.click('#rgo');t('بدون اسم ما بيبعت','اسمك' in await g.inner_text('#re'))
    await g.fill('#rn','أبو مثال');await g.fill('#rp','٠٧٩١٢٣');await g.click('#rgo');t('رقم ناقص ما بيبعت','10 أرقام' in await g.inner_text('#re'))
    await g.fill('#rp','٠٧٩٠٠٠٠٠٠٠');t('الأرقام العربية بتتحوّل',await g.input_value('#rp')=='0790000000')
    await g.fill('#ra','عمان - خلدا');await g.click('#rgo');await g.wait_for_selector('.ok')
    c=await g.evaluate("__calls.filter(c=>c[0]==='marketRequest').map(c=>c[1][0])")
    t('انبعت طلب واحد مع مفتاح الشخص',len(c)==1 and c[0]['key']=='b'*16 and c[0]['phone']=='0790000000' and c[0]['website']=='',c)
    await g.screenshot(path=os.environ.get('SHOT','/tmp')+'/talab2.png')
    t('ما في عرض زايد',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    t('ما في إشي مخزّن على الجهاز',await g.evaluate("localStorage.length+sessionStorage.length")==0)
    t('بدون أخطاء',not E,E);await b.close()
asyncio.run(go());print('النتيجة: كله نجح' if ok else 'في فشل');exit(0 if ok else 1)
