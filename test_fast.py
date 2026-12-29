# الشاشات السريعة: ذاكرة + تحديث بالخلفية. بيانات وهمية بس
src=open('test_screens.py').read().split('SM=')[0]; exec(src)
from playwright.async_api import async_playwright
M=M.replace("setTimeout(()=>g({ok:true,data:a==='getCase'?C[p.id]:(D[a]===undefined?[]:D[a])}),30)",
"""window.D=D;window.C=C;const v=()=>JSON.parse(JSON.stringify(a==='getCase'?C[p.id]:a==='getStaff'?{s:Object.assign({},D.listStaff[0]),cases:[],payouts:[],repl:[]}:(D[a]===undefined?[]:D[a])));const x=window.__auth?{ok:false,auth:true,error:'انتهت'}:null;const val=v();if(window.__fail)return setTimeout(()=>bad&&bad(new Error('ما في نت')),50);setTimeout(()=>g(x||{ok:true,data:val}),window.__ms||30)""").replace("withFailureHandler(){return this}","withFailureHandler(f){bad=f;return this}").replace("let ok;","let ok,bad;")
bad=0
def ck(n,v,x=''):
  global bad
  if not v: bad+=1
  print(('✅ ' if v else '❌ ')+n, '' if v else x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.add_init_script(M);await g.goto(PAGE)
    ev=g.evaluate; w=g.wait_for_timeout; txt=lambda:ev("document.querySelector('#app').innerText"); n=lambda a:ev(f"__calls.filter(x=>x==='{a}').length")
    await w(1200)
    ck('الرئيسية طلعت',await ev("!!document.querySelector('.kpis')")); ck('الرئيسية انطلبت مرة وحدة بالبداية',await n('getDashboard')==1,await ev('__calls.join()'))
    ck('الحالات والطاقم جهزوا بالخلفية',await n('listCases')==1 and await n('listStaff')==1)
    await ev("window.__ms=900"); await ev("go('cases')"); ck('الحالات فوراً بدون دوّارة',await ev("!!document.querySelector('#cl [data-c]')&&!document.querySelector('#app .loading')"))
    ck('السهم بيلف وقت التحديث',await ev("document.querySelector('#rf').classList.contains('on')"))
    await ev("D.listCases[0].ptName='اسم جديد'"); await w(1100); ck('السهم وقف',not await ev("document.querySelector('#rf').classList.contains('on')"))
    await ev("go('dash')"); await w(100); await ev("go('cases')"); await w(1100); ck('التعديل الجديد وصل لحاله','اسم جديد' in await txt())
    # وهو عم يكتب بالبحث ما بتتبدّل
    await ev("D.listCases[0].ptName='اسم ثالث'"); await ev("go('dash')"); await w(80); await ev("go('cases')"); await g.focus('#q'); await g.keyboard.type('ا'); await w(1200)
    ck('ما تبدّلت وهو عم يكتب',await ev("document.activeElement.id==='q'&&document.querySelector('#q').value==='ا'")); await ev("document.activeElement.blur()"); await w(500); ck('اتحدّثت بعد ما خلص','اسم ثالث' in await ev("document.querySelector('#cl').innerText") and await ev("document.querySelector('#q').value")=='ا'); await ev("S.q=''")
    # الحالة: أول مرة، بعدين من الذاكرة مع قفل
    await ev("S.caseTab='pay';go('case','B-1')"); await w(1100); ck('أول فتحة للحالة بتستنى وبدون قفل',not await ev("document.querySelector('#app').classList.contains('old')"))
    await ev("go('cases')"); await w(50); await ev("C['B-1'].c.ptName='تعديل مهند';S.caseTab='sum';go('case','B-1')")
    ck('الحالة فوراً',await ev("!!document.querySelector('#tc')")); ck('مقفولة لحد التحديث',await ev("document.querySelector('#app').classList.contains('old')"))
    await ev("document.querySelector('#edit').click()"); ck('التعديل ما بيفتح على معلومات قديمة',await ev("S.view==='case'&&!document.querySelector('#ftitle')"))
    await ev("document.querySelector('[data-t=pt]').click()"); ck('التبويبات شغّالة وقت القفل',await ev("S.caseTab==='pt'"))
    await w(1100); ck('انفتح القفل بالاسم الجديد',(not await ev("document.querySelector('#app').classList.contains('old')")) and 'تعديل مهند' in await txt()); ck('ضل على نفس التبويب',await ev("S.caseTab==='pt'"))
    await ev("document.querySelector('#edit').click()"); await w(150); ck('التعديل بيفتح على الجديد','تعديل مهند' in await ev("document.querySelector('[data-k=ptName]').value")); await ev("S.dirty=false;up()"); await w(1100)
    # حفظ بيمسح الذاكرة
    await ev("window.__ms=300;D.getDashboard.debts=111;call('addPayment',{caseId:'B-1'})"); ck('الحفظ مسح الذاكرة',await ev("MEM.size===0")); await w(400); ck('وبعد الجواب كمان',await ev("MEM.size===0"))
    await ev("go('dash')"); ck('بعد الحفظ ما بيطلع رقم قديم',await ev("!!document.querySelector('#app .loading')")); await w(1500); ck('الرقم الجديد',await ev("document.querySelector('.kpis').innerText.includes('111')"))
    # جواب انطلب قبل الحفظ ما بينخزن
    await ev("memClear();window.__ms=500;window.__p=memFetch('listCases')"); await ev("window.__ms=50;call('setStatus',{id:'B-1'})"); await w(700); ck('جواب قديم ما انخزن بعد الحفظ',await ev("!memGet(memKey('listCases'))"))
    # بدون نت
    await ev("window.__ms=30;go('cases')"); await w(300); await ev("go('dash')"); await w(300); await ev("window.__fail=1;go('cases')"); await w(300)
    ck('بدون نت: آخر معلومات مع تنبيه',await ev("!!document.querySelector('#cl [data-c]')&&[...document.querySelectorAll('.toast')].some(t=>t.textContent.includes('آخر معلومات'))"))
    await ev("window.__fail=0;S.caseTab='sum';go('case','B-2')"); await w(300); await ev("go('dash')"); await w(200); await ev("window.__fail=1;go('case','B-2')"); await w(300); ck('الحالة بدون نت: زر جرّب كمان',await ev("!!document.querySelector('#again')&&!document.querySelector('#app').classList.contains('old')")); await ev("window.__fail=0")
    # مكان التمرير بالرجوع
    await ev("go('cases')"); await w(300); await ev("document.body.style.minHeight='3000px';window.scrollTo(0,400)"); await ev("go('case','B-1')"); await w(300); await ev("window.__ms=900;up('cases')"); await w(200); ck('الرجوع لنفس المكان فوراً',abs(await ev("scrollY")-400)<5,await ev("scrollY"))
    await ev("window.scrollTo(0,150)"); await w(1100); ck('وما بينط بعد التحديث',abs(await ev("scrollY")-150)<5,await ev("scrollY"))
    await ev("window.__ms=30;go('staff')"); await w(200); await ev("go('staffOne','s1')"); await w(300); ck('صفحة الشخص','سامر' in await txt())
    # على الجهاز ما في معلومات مرضى، والخروج بيمسح
    ck('ما في معلومات على الجهاز',await ev("!JSON.stringify(localStorage).includes('خالد')&&!JSON.stringify(sessionStorage).includes('خالد')&&!JSON.stringify(localStorage).includes('ptName')"))
    await ev("window.__auth=1;go('dash')"); await w(300); ck('انتهاء الجلسة: دخول وذاكرة فاضية',await ev("!!document.querySelector('#lu')&&MEM.size===0")); await ev("document.querySelector('#lu').value='yasin'"); await w(400); ck('شاشة الدخول ما بتنمسح',await ev("document.querySelector('#lu').value==='yasin'"))
    ck('بدون أخطاء',not E,E); print('النتيجة:','كله نجح' if not bad else f'{bad} فشلوا'); await b.close()
asyncio.run(go())
