# فحص نوع الطاقم (ممرض/ممرضة/مرافق/مرافقة) ببيانات وهمية: SYS=… python3 test_types.py
src=open('test_apps.py').read().split('import asyncio\nfrom')[0]; exec(src)
import asyncio
from playwright.async_api import async_playwright
ST=[dict(id='s1',name='رنا مثال',type='ممرضة',area='عمان',phone='0790000001',active='نعم'),dict(id='s2',name='سامر مثال',type='مرافق',area='عمان',phone='0790000002',active='نعم'),dict(id='s3',name='منى مثال',type='مرافقة',area='الزرقاء',phone='0790000003',active='نعم'),dict(id='s4',name='قديم مثال',type='ممرض/ة',area='عمان',phone='0790000004',active='نعم')]
AP=[dict(APPS[0],key='P1',typeRaw='ممرض/ة',type='ممرض',gender='أنثى'),dict(APPS[0],key='P2',typeRaw='مرافقة',type='مرافق',gender=''),dict(APPS[0],key='P3',typeRaw='ممرض/ة',type='ممرض',gender='ذكر'),dict(APPS[0],key='P4',typeRaw='مرافق/ة',type='مرافق',gender='')]
M=M.replace(json.dumps(APPS),json.dumps(AP))+";D.listStaff=%s;"%json.dumps(ST)
R=[]
def ok(c,t,x=''): R.append(bool(c));print(('✅ ' if c else '❌ ')+t,x)
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(800)
    await g.evaluate("go('staff')");await g.wait_for_selector('#sl [data-s]')
    n=lambda: g.evaluate("[...document.querySelectorAll('#sl [data-s]')].map(e=>e.dataset.s).join()")
    await g.click('.chips [data-f="ممرض"]');ok(await n()=='s1,s4','فلتر «ممرض» بيبيّن الممرضة كمان',await n())
    await g.click('.chips [data-f="مرافق"]');ok(await n()=='s2,s3','فلتر «مرافق» بيبيّن المرافقة كمان',await n())
    await g.click('#adds');await g.wait_for_selector('.modal [data-k="type"]')
    ok(await g.evaluate("[...document.querySelectorAll('.modal [data-k=type] option')].map(o=>o.value).join()")=='ممرض,ممرضة,مرافق,مرافقة','النموذج فيه الأربع أنواع')
    await g.screenshot(path='ty0.png')
    for s in ST:
      await g.evaluate("s=>{document.querySelectorAll('.modal-bg').forEach(e=>e.remove());staffForm(s)}",s);v=await g.input_value('.modal [data-k="type"]')
      ok(v==s['type'],'فتح ملف وحفظه ما بيغيّر النوع: '+s['type'],v)
    vis="[...document.querySelectorAll('.modal label')].filter(e=>e.offsetParent).map(e=>e.textContent).join('|')"
    op="s=>{document.querySelectorAll('.modal-bg').forEach(e=>e.remove());staffForm(s)}"
    await g.evaluate(op,ST[2]);v=await g.evaluate(vis);ok('مزاولة' not in v and 'تخصص' not in v and 'الخبرة' in v and 'صورة الهوية' in v,'المرافقة: خبرة وهوية بس، بدون مزاولة ولا تخصص',v);await g.screenshot(path='ty_comp.png')
    await g.select_option('.modal [data-k="type"]','ممرضة');v=await g.evaluate(vis);ok('رقم المزاولة' in v and 'انتهاء المزاولة' in v and 'صورة المزاولة' in v and 'التخصص / الخبرة' in v,'غيّرنا النوع لممرضة: طلعت المزاولة والتخصص');await g.screenshot(path='ty_nurse.png')
    await g.select_option('.modal [data-k="type"]','مرافق');ok('مزاولة' not in await g.evaluate(vis),'رجّعناه مرافق: اختفت')
    await g.evaluate("window.__staff=null");await g.evaluate(op,dict(ST[1],licenseNo='777',licenseExpiry='2027-05-01',specialty='خبرة 3 سنين'));await g.click('#ssv');await g.wait_for_timeout(500);z=(await g.evaluate("window.__staff"))['s']
    ok(z['licenseNo']=='777' and z['licenseExpiry']=='2027-05-01' and z['specialty']=='خبرة 3 سنين','بيانات قديمة مخفية ما بتنمسح مع الحفظ')
    one="s=>{document.querySelectorAll('.modal-bg').forEach(e=>e.remove());paintStaffOne({s,cases:[],payouts:[],repl:[]});return [...document.querySelectorAll('.kv dt')].map(e=>e.textContent).join('|')}"
    v=await g.evaluate(one,ST[1]);ok('المزاولة' not in v and 'التخصص' not in v and 'الخبرة' in v,'صفحة المرافق بدون مزاولة ولا تخصص',v)
    v=await g.evaluate(one,ST[0]);ok('المزاولة' in v and 'التخصص' in v,'صفحة الممرضة فيها المزاولة والتخصص')
    v=await g.evaluate(one,dict(ST[1],licenseNo='777'));ok('المزاولة' in v,'مرافق إله مزاولة مسجّلة: بتضل ظاهرة')
    await g.evaluate("window.__staff=null");await g.evaluate("s=>{document.querySelectorAll('.modal-bg').forEach(e=>e.remove());staffForm(s)}",ST[0]);await g.click('#ssv');await g.wait_for_timeout(500)
    ok((await g.evaluate("window.__staff"))['s']['type']=='ممرضة','اللي بينبعت للحفظ «ممرضة»')
    for k,w in [('P1','ممرضة'),('P2','مرافقة'),('P3','ممرض'),('P4','مرافق')]:
      await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('apps','')");await g.wait_for_selector(f'[data-add="{k}"]');await g.click(f'[data-add="{k}"]');await g.wait_for_selector('.modal [data-k="type"]')
      v=await g.input_value('.modal [data-k="type"]');ok(v==w,'متقدم '+k+' بيتعبّى '+w,v)
    ok(not E,'بدون أخطاء',E);await b.close()
asyncio.run(go());print('النتيجة:','كله نجح' if all(R) else 'في فشل');exit(0 if all(R) else 1)
