# فحص صفحة «اطلب ممرض» ببيانات وهمية: TALAB=…/talab/index.html python3 test_talab.py
# (31/12: «اطلب» بتفتح واتساب المركز مباشرة، وكبسة اتصال، والنموذج صار «اترك رقمك»)
import os,asyncio,json
from urllib.parse import unquote
from playwright.async_api import async_playwright
PAGE='file://'+os.path.abspath(os.environ.get('TALAB','talab/index.html'))
IMG='data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AN//Z'
L=[dict(key='a'*16,first='رنا',type='ممرض',fem=True,specialty='',gov='الزرقاء',rating=None,free=True,freeFrom=''),
   dict(key='b'*16,first='سامر',type='مرافق',fem=False,specialty='كبار سن',gov='عمان',rating=4.5,free=False,freeFrom='2027-01-10'),
   dict(key='c'*16,first='منى',type='مرافق',fem=True,specialty='كبار سن',gov='عمان',rating=5,free=True,freeFrom=''),
   dict(key='d'*16,first='خالد',type='ممرض',fem=False,specialty='عناية جروح',gov='عمان',rating=None,free=True,freeFrom='')]
PH={'b'*16:IMG,'a'*16:'javascript:alert(1)'}
M="window.__calls=[];window.__mock=(fn,a)=>{__calls.push([fn,a]);return new Promise(r=>setTimeout(()=>r(fn==='marketList'?{ok:true,data:%s}:fn==='marketPhotos'?{ok:true,data:%s}:fn==='marketRequest'?{ok:true,data:{done:true}}:{ok:false}),30))}"%(json.dumps(L,ensure_ascii=False),json.dumps(PH))
ok=True
def t(n,c,x=''):
  global ok; ok=ok and bool(c); print(('✅ ' if c else '❌ ')+n,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(400)
    SH=os.environ.get('SHOT','/tmp')
    t('بيطلع الأربعة',await g.locator('.card.p').count()==4)
    txt=await g.inner_text('#app');t('ما في أرقام بالصفحة',not any(s in txt for s in ['079','078','077']))
    t('المشغول بيقول لإيمتى','متاح بعد الأحد 10/1' in txt);
    kinds=await g.evaluate("[...document.querySelectorAll('.card.p')].map(c=>c.querySelector('b').textContent+':'+c.querySelector('.mut').textContent.split(' · ')[0])")
    t('كل واحد بنوعه: ممرضة، مرافق، مرافقة، ممرض',kinds==['رنا:ممرضة','سامر:مرافق','منى:مرافقة','خالد:ممرض'],kinds)
    import re
    src=await g.evaluate("document.documentElement.outerHTML");nums=set(re.findall(r'(?:\+?962|0)7[789]\d{7}',src));t('ولا رقم غير رقم المركز، حتى بالمخفي',nums<={'962789188998','+962789188998'},nums)
    t('الصورة المعتمدة بتطلع، والرابط الغريب لا',await g.locator('img.av.ph').count()==1 and await g.get_attribute('img.av.ph','src')==IMG)
    await g.screenshot(path=SH+'/talab0.png',full_page=True)
    h=await g.locator('[data-wa]').nth(1).get_attribute('href');u=unquote(h)
    t('«اطلب» بتفتح واتساب المركز مباشرة ومعها اسم الشخص',h.startswith('https://wa.me/962789188998?text=') and 'سامر (مرافق، كبار سن، عمان)' in u,u)
    t('رسالة المؤنث صح','رنا (ممرضة، الزرقاء)' in unquote(await g.locator('[data-wa]').nth(0).get_attribute('href')))
    tel=await g.evaluate("[...document.querySelectorAll('a[href^=\"tel:\"]')].map(a=>a.getAttribute('href'))")
    t('كبسة اتصال لكل شخص وتحت، ورقم المركز بس',len(tel)==5 and set(tel)=={'tel:+962789188998'},tel)
    small=await g.evaluate("[...document.querySelectorAll('.btn')].filter(e=>e.offsetHeight<42).length");t('الأزرار 42 أو أكثر',small==0)
    await g.click('.chip[data-v="مرافق"]');t('فلتر الخدمة: مرافق ومرافقة',await g.locator('.card.p').count()==2)
    await g.select_option('#fg','عمان');a=unquote(await g.get_attribute('#anyWa','href'));t('مش عارف مين: الرسالة فيها الخدمة والمحافظة','مرافق' in a and 'عمان' in a,a);await g.select_option('#fg','')
    await g.click('.chip[data-v="مرافق"]');await g.select_option('#fx','f');t('فلتر نساء: ممرضة ومرافقة',await g.locator('.card.p').count()==2)
    await g.select_option('#fx','');await g.select_option('#fg','إربد');t('محافظة فاضية: رسالة بدل قائمة فاضية','اطلب ونحنا بنلاقيلك' in await g.inner_text('#app'))
    await g.select_option('#fg','');await g.click('#any');await g.wait_for_selector('.sheet')
    await g.screenshot(path=SH+'/talab1.png')
    await g.click('#rgo');t('بدون خدمة ما بيبعت','الخدمة' in await g.inner_text('#re'));await g.select_option('#rs','مرافق')
    await g.click('#rgo');t('بدون اسم ما بيبعت','اسمك' in await g.inner_text('#re'))
    await g.fill('#rn','أبو مثال');await g.fill('#rp','٠٧٩١٢٣');await g.click('#rgo');t('رقم ناقص ما بيبعت','10 أرقام' in await g.inner_text('#re'))
    await g.fill('#rp','٠٧٩٠٠٠٠٠٠٠');t('الأرقام العربية بتتحوّل',await g.input_value('#rp')=='0790000000')
    await g.fill('#ra','عمان - خلدا');await g.click('#rgo');await g.wait_for_selector('.ok')
    c=await g.evaluate("__calls.filter(c=>c[0]==='marketRequest').map(c=>c[1][0])")
    t('انبعت طلب واحد',len(c)==1 and c[0]['key']=='' and c[0]['phone']=='0790000000' and c[0]['website']=='',c)
    await g.screenshot(path=SH+'/talab2.png')
    t('ما في عرض زايد',await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    t('ما في إشي مخزّن على الجهاز',await g.evaluate("localStorage.length+sessionStorage.length")==0)
    t('بدون أخطاء',not E,E);await b.close()
asyncio.run(go());print('النتيجة: كله نجح' if ok else 'في فشل');exit(0 if ok else 1)
