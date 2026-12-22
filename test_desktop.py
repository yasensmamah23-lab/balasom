import os,asyncio,json,sys
exec(open('test_screens.py').read().split('SM="""')[0])
A=[('red','pay','دفعة متأخرة: البراك عراقية — 520 د.أ بتاريخ 2026-12-14'),('red','staff','حالة البراك عراقية بدون ممرض/مرافق'),('red','pay','دفعة متأخرة: — 20 د.أ بتاريخ 2026-12-12'),('red','renew','باقة خلصت 2026-12-12 — جدّد أو سكّر الحالة'),('gold','contract','عقد البراك عراقية مش موقّع'),('blue','call','اتصال رضا: ام علي (ام علي )')]*3
D['getDashboard'].update(alerts=[dict(level=l,type=t,text=x,caseId='B-1') for l,t,x in A],active=[dict(id='B-%d'%i,ptName=['البراك عراقية','العباسي','','ام علي','العمري'][i],svc='مرافق 24 ساعة',staffName='',endDate='2027-01-12') for i in range(5)],bySourceAll=[dict(k='إعلان فيسبوك/إنستغرام',n=3),dict(k='غير محدد',n=2),dict(k='توصية',n=1)],bySourceConv=[dict(k='إعلان فيسبوك/إنستغرام',n=3)],topServices=[dict(k='مرافق 8 ساعة',n=3)],topAreas=[dict(k='الرابية',n=1)],debts=1860,staffDue=1455,profit=445,leads=6,converted=5,conv=83,activeCount=5)
exec([l for l in open('test_screens.py').read().splitlines() if l.startswith('M=')][0])
from playwright.async_api import async_playwright
# فحص: الموبايل بوضع «موقع سطح المكتب» + التنبيهات المجمّعة (بيانات وهمية)
R=[]
def ok(c,t,x=''): R.append(c);print(('✅ ' if c else '❌ ')+t,x)
async def run(b,desk):
    o=dict(viewport={"width":980,"height":2141},screen={"width":412,"height":900},is_mobile=False,has_touch=True) if desk else dict(viewport={"width":412,"height":900},is_mobile=True,has_touch=True)
    x=await b.new_context(locale='ar',**o);g=await x.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(1200)
    z=await g.evaluate("document.documentElement.style.zoom")
    return g,z,E
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    g,z,E=await run(b,True);ok(z and 2.2<float(z)<2.6,'وضع سطح المكتب: بيكبّر لعرض الموبايل',z)
    ok(await g.evaluate("getComputedStyle(document.querySelector('.kpis')).gridTemplateColumns.split(' ').length")==2,'الأرقام عمودين')
    g2,z2,E2=await run(b,False);ok(not z2,'موبايل عادي: ما في تكبير',z2)
    n=await g2.evaluate("document.querySelectorAll('.agrp').length");ok(n==5,'التنبيهات بخمس مجموعات',n)
    first=await g2.evaluate("document.querySelector('#app .alert').className");ok('red' in first,'الأحمر أول',first)
    await g2.click('[data-g]');await g2.wait_for_timeout(300)
    ok(await g2.evaluate("document.querySelectorAll('.agrp.open .sub .alert').length")==6,'الكبسة بتفتح التفاصيل')
    await g2.click('.agrp.open .sub .alert');await g2.wait_for_timeout(800)
    ok(await g2.evaluate("!!document.querySelector('[data-t=pay]')"),'تنبيه بالتفاصيل بيفتح الحالة')
    ok(not E and not E2,'بدون أخطاء',E+E2);print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
