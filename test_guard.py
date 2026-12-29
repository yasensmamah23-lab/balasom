# قفل الأمان بالشاشة (29/12): رسالة بدون رقم، رقم المرافق، وقطع النت وسط الحفظ. بيانات وهمية، وولا طلب بيطلع
import http.server,threading,functools
exec(open('test_app.py').read().split('\nasync def go')[0])
from playwright.async_api import async_playwright
mode=['ok']; saves=[]
async def back(route):
    b=json.loads(route.request.post_data); h={'Access-Control-Allow-Origin':'*'}; f,a=b['fn'],b['args']
    if f=='login': r=dict(ok=True,token='x')
    elif f=='staffAdmin': r=dict(ok=True,data={'phone':'0790000000','active':'نعم','hasPin':True} if a[1]=='get' else '')
    elif f=='famAdmin': r=dict(ok=True,data=None)
    elif f=='expAdmin' and a[1]=='list': r=dict(ok=True,data=dict(total=0,items=[]))
    elif f=='officeAdmin': r=dict(ok=True,data=dict(cases=[]) if a[1]=='missing' else [])
    elif f=='api' and a[1].startswith(('get','list')):
        p=a[2]; r=dict(ok=True,data=C[p['id']] if a[1]=='getCase' else dict(s=D['listStaff'][0],cases=[],payouts=[],repl=[]) if a[1]=='getStaff' else D.get(a[1],[]))
    else:
        saves.append((f,a[1],b.get('rid'),a[2]))
        if mode[0]=='lost': return await route.abort()
        if mode[0]=='html': return await route.fulfill(headers=h,body='<html>Sorry</html>')
        if mode[0]=='pending': r=dict(ok=False,pending=True,error='الحفظ الأول لسا ماشي')
        else: r=dict(ok=True,data=dict(id='x1',accessOff=True))
    await route.fulfill(headers=h,json=r)
async def go():
  C['B-2']['c']['reqPhone']=''
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome"); x=await b.new_context(viewport={"width":390,"height":844},locale='ar'); await x.route('**/*',other); await x.route('https://script.google.com/**',back)
    g=await x.new_page(); E=[]; g.on('pageerror',lambda e:E.append(str(e))); g.on('dialog',lambda d:asyncio.ensure_future(d.accept())); W=g.wait_for_timeout; ev=g.evaluate
    await g.goto(U); await g.fill('#lu','a'); await g.fill('#lp','b'); await g.click('#lb')
    for _ in range(2):
      await g.wait_for_selector('#lock .pad'); await W(150)
      for d in '2468': await g.click(f'#lock .pad button[data-d="{d}"]')
      await W(250)
    await g.wait_for_selector('[data-q]')
    async def case(i,t): await ev("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.dirty=false;go('dash');1"); await W(500); await ev(f"S.caseTab='{t}';go('case','{i}');1"); await W(700)
    toast=lambda: ev("[...document.querySelectorAll('.toast')].map(t=>t.textContent).join(' ')")
    # رسالة بدون رقم
    await case('B-2','sum'); await ev("waMsg('تقرير للأهل',CUR.c.reqPhone,'معلومات مريض');1"); ck('بدون رقم: ما في رابط واتساب',await g.get_attribute('#wgo','href') is None); ck('ومكتوب ليش','ما في رقم' in await g.inner_text('#wh'))
    n=len(x.pages); await g.click('#wgo'); await W(300); ck('الكبسة ما بتفتح إشي',len(x.pages)==n and not outside)
    await g.fill('#wp','07911'); ck('رقم ناقص: لسا مقفول',await g.get_attribute('#wgo','href') is None); await g.fill('#wp','٠٧٩٠٠٠٠٠٠١'); ck('رقم كامل: بيفتح للرقم',(await g.get_attribute('#wgo','href')).startswith('https://wa.me/962790000001?'))
    await ev("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('dash');1"); await W(500); await g.click('#msum'); ck('ملخص الشهر: بتختار لمين زي قبل',(await g.get_attribute('#wgo','href')).startswith('https://wa.me/?text='))
    # دفعة وضاع الجواب
    for m in ('lost','html'):
      saves.clear(); await case('B-1','pay'); await ev("document.querySelector('#addp').click()"); await g.fill('#pa','100'); mode[0]=m; await g.click('#ps'); await W(500); ck(f'ضاع الجواب ({m}): رسالة واضحة','ما بتنسجّل مرتين' in await toast()); 
      if m=='lost': mode[0]='pending'; await g.click('#ps'); await W(400)
      mode[0]='ok'; await g.click('#ps'); await W(700); r=[s[2] for s in saves if s[1]=='addPayment']; ck('كل المحاولات بنفس رقم الحفظ',len(r)==(3 if m=='lost' else 2) and len(set(r))==1 and len(r[0])>=16)
    saves.clear()
    for _ in range(2): await case('B-1','pay'); await ev("document.querySelector('#addp').click()"); await g.fill('#pa','100'); await g.click('#ps'); await W(600)
    r=[s[2] for s in saves if s[1]=='addPayment']; ck('دفعتين فعليات: رقمين مختلفين',len(r)==2 and r[0]!=r[1])
    # نفس الصورة ما بتنرفع مرتين
    saves.clear(); await case('B-1','pay'); await ev("document.querySelector('#addp').click()"); await g.fill('#pa','50'); await g.set_input_files('#pf',files=[dict(name='r.pdf',mimeType='application/pdf',buffer=b'%PDF-1')]); await g.click('#ps'); await W(150); 
    await W(600); await case('B-1','pay'); saves.clear(); await ev("document.querySelector('#addp').click()"); await g.fill('#pa','51'); await g.set_input_files('#pf',files=[dict(name='r.pdf',mimeType='application/pdf',buffer=b'%PDF-1')])
    async def once(route):
      q=json.loads(route.request.post_data)
      if q['fn']=='api' and q['args'][1]=='addPayment' and not once.d: once.d=1; saves.append(('api','addPayment',q['rid'],q['args'][2])); return await route.abort()
      return await back(route)
    once.d=0; await x.route('https://script.google.com/**',once); await g.click('#ps'); await W(600); await g.click('#ps'); await W(600)
    ck('مع إيصال: الملف مرة، والدفعة بنفس الرقم',sum(s[1]=='uploadFile' for s in saves)==1 and len({s[2] for s in saves if s[1]=='addPayment'})==1 and sum(s[1]=='addPayment' for s in saves)==2)
    # الطلبات العادية بدون rid، وصفحة الشخص
    await ev("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('staff');1"); await W(500); await ev("go('staffOne','s1');1"); await W(900); await g.click('#tqNew'); ck('الرابط برقم الملف مش الرقم القديم',await g.input_value('#tph')==D['listStaff'][0]['phone'] and await g.get_attribute('#tph','readonly') is not None)
    await ev("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());1"); await g.click('#ed'); await g.fill('.modal [data-k=phone]','0791234567'); await g.click('#ssv'); await W(500); ck('تغيير الرقم: بيخبّرك إنه انوقف القديم','وقفنا دخول الرقم القديم' in await toast())
    ck('ما في طلب لجهة خارجية',not outside); ck('بدون أخطاء',not E); print(E,'النتيجة:','كله نجح' if not bad else bad); await b.close()
asyncio.run(go())
