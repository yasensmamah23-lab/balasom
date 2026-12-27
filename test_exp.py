# فحص مصاريف المكتب ببيانات وهمية: SYS=... python3 test_exp.py
import asyncio
exec(open('test_screens.py').read().split('\nasync def go')[0])
X="""(()=>{const R=window.google.script.run;let st=[{id:'Ea',date:'2026-12-03',category:'📣 دعاية وإعلان',amount:40,note:'إعلان تجريبي'}],n=0;window.__exp=st;
R.expAdmin=function(t,a,p){const g=R.__ok;setTimeout(()=>{if(a==='list'){const it=st.filter(x=>x.date.slice(0,7)===p.month).sort((x,y)=>x.date<y.date?1:-1);g({ok:true,data:{month:p.month,items:it,total:it.reduce((s,x)=>s+x.amount,0)}})}
else if(a==='add'){st.push({id:'E'+(++n),date:p.date,category:p.category,amount:+p.amount,note:p.note});g({ok:true,data:{id:'E'+n}})}
else if(a==='del'){st.splice(st.findIndex(x=>x.id===p.id),1);g({ok:true,data:true})}},30)};
const w=R.withSuccessHandler;R.withSuccessHandler=function(f){R.__ok=f;return w.call(this,f)}})()"""
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");ok=True;E=[]
    def t(n,c,x=''):
      nonlocal ok;ok&=bool(c);print('✅' if c else '❌',n,x)
    for mode in ('ready','soon'):
      x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page()
      g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M)
      if mode=='ready': await g.add_init_script(X)
      await g.goto(PAGE);await g.wait_for_timeout(900)
      v=await g.text_content('#expV');nn=await g.text_content('#expN')
      if mode=='soon':
        t('الرئيسية بدون الخطوة: ناقصها خطوة',v=='—' and 'ناقصها' in nn,(v,nn))
        await g.click('#expK');await g.wait_for_timeout(500);t('الشاشة بتقول ناقصها خطوة','ناقصها خطوة' in await g.text_content('#app'))
        await g.screenshot(path='exp_soon.png');await x.close();continue
      t('الرئيسية: مصاريف الشهر',v=='0' or v=='40',(v,nn))
      await g.screenshot(path='exp_dash.png',full_page=True)
      await g.click('#expK');await g.wait_for_timeout(500)
      await g.screenshot(path='exp0.png')
      await g.click('#xS');await g.wait_for_timeout(200);t('بدون نوع ما بينحفظ',await g.evaluate("__exp.length")==1)
      await g.click('[data-x="📣 دعاية وإعلان"]');await g.click('#xS');await g.wait_for_timeout(200);t('بدون مبلغ ما بينحفظ',await g.evaluate("__exp.length")==1)
      await g.fill('#xA','25');await g.fill('#xN','بوست ممول');await g.click('#xS');await g.wait_for_timeout(700)
      t('انحفظ مصروف الدعاية',await g.evaluate("__exp.some(x=>x.amount===25&&x.category==='📣 دعاية وإعلان'&&x.note==='بوست ممول')"))
      await g.click('[data-x=""]');t('غير هيك بيفتح خانة',await g.is_visible('#xO'))
      await g.fill('#xO','قرطاسية');await g.fill('#xA','7.5');await g.click('#xS');await g.wait_for_timeout(700)
      t('انحفظ غير هيك',await g.evaluate("__exp.some(x=>x.category==='قرطاسية'&&x.amount===7.5)"))
      body=await g.text_content('#app');cur=await g.evaluate("today().slice(0,7)")
      t('المجموع بالشاشة','32.5' in body or '72.5' in body,cur)
      await g.screenshot(path='exp1.png',full_page=True)
      g.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
      n0=await g.evaluate("__exp.length");await g.click('[data-del]');await g.wait_for_timeout(700);t('حذف',await g.evaluate("__exp.length")==n0-1)
      t('الشهر الجاي مقفول',await g.is_disabled('#mN'))
      await g.click('#mP');await g.wait_for_timeout(500);t('الشهر اللي قبل',await g.is_enabled('#mN'))
      await g.click('#bk');await g.wait_for_timeout(700);t('رجوع للرئيسية',await g.is_visible('#expK'))
      ow=await g.evaluate("document.documentElement.scrollWidth>innerWidth");t('ما في عرض زايد',not ow)
      await x.close()
    t('بدون أخطاء',not E,E);print('النتيجة:','كله نجح' if ok else 'في فشل');await b.close()
from playwright.async_api import async_playwright
asyncio.run(go())
