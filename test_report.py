import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
import asyncio,json,datetime
from playwright.async_api import async_playwright
T=datetime.date.today().isoformat(); Y=(datetime.date.today()-datetime.timedelta(1)).isoformat()
def rep(i,d,**k):
    r={'_row':i,'_date':d,'رقم الحالة':'B-1','اسم الممرض / المرافق':'مثال: سامر','الحرارة (°C)':'36.8','الضغط (مثال 120/80)':'125/80','النبض':'78','نسبة الأكسجين %':'97','السكر':'140','مستوى الألم':'2','الوعي':'واعي ومتجاوب','الأكل والشرب':'طبيعي','الإخراج':'طبيعي','الجلد ومناطق الضغط':'سليم','الحركة والتقليب':'مشي بالبيت مرتين','الأدوية اللي انعطت':'دوا الضغط الصبح\nدوا السكر بعد الغدا','التقييم العام':'مستقر','ملاحظات':'نام منيح بعد الغدا','الإقرار':'x'}; r.update(k); return r
case=lambda i:dict(id=i,ptName={'B-1':'الحاج أبو خالد','B-2':'الحجّة أم علي','B-3':'أبو سامي'}[i],ptAge='74',ptGender='ذكر',reqName='خالد',reqPhone='0790000000',staffId='s1',status='شغّالة',serviceType='companion',shift='12',startDate=Y,endDate=T)
REPS={'B-1':[rep(2,T),rep(1,Y,**{'الأكل والشرب':'قليل'})],'B-2':[rep(5,T,**{'الضغط (مثال 120/80)':'185/100','الوعي':'مشوّش','التقييم العام':'أسوأ ويحتاج متابعة'})],'B-3':[]}
D={'getBoot':dict(me=dict(name='ياسين'),statuses=['شغّالة'],settings=dict(nursePrefill='https://example.com/form?c=__CASE__&n=__NAME__')),
'getDashboard':dict(alerts=[],bySourceConv=[],bySourceAll=[],month='12',activeCount=3,availStaff=[],income=0,profit=0,debts=0,staffDue=0,leads=0,converted=0,conv=0,satisfaction=None,ratingsCount=0,topServices=[],topAreas=[],active=[dict(id=i,ptName=case(i)['ptName'],svc='مرافق 12 ساعة',staffName='سامر',endDate=T) for i in REPS])}
C={i:dict(c=case(i),fin={},reports=REPS[i],staff=[dict(id='s1',name='سامر',phone='0791111111',type='مرافق')],payments=[],payouts=[],leaves=[],replacements=[],calls=[],complaints=[],feedback=[],logs=[]) for i in REPS}
M="""localStorage.setItem('bt','x');if(!localStorage.getItem('pin'))localStorage.setItem('pin',JSON.stringify({s:'tsalt',h:'e4fa291a0962f4ca7d7b562c09ee1bd70ccdfc5535988085596cd85602a5e055'}));setInterval(()=>{const L=document.getElementById('lock');if(L&&!window.__manualPin&&!L.__t){L.__t=1;setTimeout(()=>['1','3','5','7'].forEach(d=>[...L.querySelectorAll('.pad button')].find(b=>b.textContent===d).click()),0)}},40);const D=%s,C=%s;let ok;window.google={script:{run:{withSuccessHandler(f){ok=f;return this},withFailureHandler(){return this},api(t,a,p){const g=ok;setTimeout(()=>g({ok:true,data:a==='getCase'?C[p.id]:D[a]}),30)}}}}"""%(json.dumps(D),json.dumps(C))
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(900)
    await g.evaluate("document.querySelector('[data-q]').scrollIntoView({block:'center'})");await g.screenshot(path="a.png")
    for i,n in(("B-1","b"),("B-2","c"),("B-3","d")):
      await g.click(f'[data-q="{i}"]');await g.wait_for_selector('#wt');await g.wait_for_timeout(200);await g.evaluate("const t=document.querySelector('#wt');t.style.height='auto';t.style.height=t.scrollHeight+'px'");await g.screenshot(path=n+".png");print(await g.input_value('#wt'),'\n',(await g.get_attribute('#wgo','href'))[:40],'\n---');await g.evaluate("document.querySelector('.modal-bg').remove()")
    await g.evaluate("S.caseTab='rep';go('case','B-1')");await g.wait_for_timeout(500)
    if await g.locator('[data-day]').count()==0: await g.click('[data-t="rep"]')
    await g.wait_for_timeout(200);await g.screenshot(path="e.png");await g.click('[data-day="1"]');await g.wait_for_selector('#wt');print((await g.input_value('#wt'))[:80]);print('errors',E);await b.close()
asyncio.run(go())
