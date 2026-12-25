import os
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
import asyncio,json,re
src=open('test_report.py').read().split('async def go')[0]; exec(src)
CASES=[dict(case(i),total=475,paid=200,remaining=275,nextDueDate=T,svc='مرافق 12 ساعة',staffName='سامر',ptArea='طبربور',source='إعلان') for i in REPS]
D['getDashboard']['alerts']=[dict(level='red',text='دفعة الحاج أبو خالد مستحقة اليوم (275 د.أ)',type='pay',caseId='B-1'),dict(level='gold',text='باقة الحجّة أم علي بتخلص بعد يومين',type='renew',caseId='B-2')]
D['getDashboard']['active'][2]['ptName']='أبو سامي';D['getBoot']['settings'].update(sources=['إعلان'],visitProcs=['غيار جرح'],prices={'companion':{'12':[25,160,475],'8':[20,125,450],'24':[30,195,550]},'nurse':{'12':[30,205,850],'8':[25,170,700],'24':[60,410,1650]}},pay={},minVisit=15); D['listCases']=CASES; D['listStaff']=[dict(id='s1',name='سامر',type='مرافق',area='عمان',phone='0791111111',active='نعم')]
for i in C: C[i]['fin']=dict(total=475,paid=200,remaining=275,nextDueDate=T,nextDueAmount=275,lastPayDate=Y,profit=100,staffOwed=375,staffPaid=0,staffLeft=375,schedule=[]);C[i].update(installments=[],busy={}); C[i]['c'].update(ptDiagnosis='جلطة قديمة',ptMeds='أسبرين',price=475,total=475)
M="""localStorage.setItem('bt','x');if(!localStorage.getItem('pin'))localStorage.setItem('pin',JSON.stringify({s:'tsalt',h:'e4fa291a0962f4ca7d7b562c09ee1bd70ccdfc5535988085596cd85602a5e055'}));setInterval(()=>{const L=document.getElementById('lock');if(L&&!window.__manualPin&&!L.__t){L.__t=1;setTimeout(()=>['1','3','5','7'].forEach(d=>[...L.querySelectorAll('.pad button')].find(b=>b.textContent===d).click()),0)}},40);const D=%s,C=%s;let ok;window.__calls=[];window.google={script:{run:{withSuccessHandler(f){ok=f;return this},withFailureHandler(){return this},api(t,a,p){const g=ok;__calls.push(a);setTimeout(()=>g({ok:true,data:a==='getCase'?C[p.id]:(D[a]===undefined?[]:D[a])}),30)}}}}"""%(json.dumps(D),json.dumps(C))
SM="""()=>[...document.querySelectorAll('button,a,input,select')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40&&e.type!='checkbox').map(e=>(e.textContent||e.placeholder||e.id).trim().slice(0,18)+':'+Math.round(e.getBoundingClientRect().height)).slice(0,12).join(' | ')+' || overflow:'+(document.documentElement.scrollWidth-innerWidth)"""
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(700);k=0
    async def shot(n):
      nonlocal k
      await g.wait_for_timeout(350);print(n,await g.evaluate(SM));await g.screenshot(path=f"s{k}.png");k+=1
    await shot('dash');await g.evaluate("go('cases')");await shot('cases')
    await g.evaluate("S.caseTab='sum';go('case','B-1')");await shot('sum')
    for t in('pt','pay','team','fu'):
      if t=='fu': await g.click('#tmore')   # المتابعة والسجل تحت «المزيد»
      await g.click(f'[data-t="{t}"]');await shot(t)
    await g.click('#edit');await shot('form');print('fields',await g.evaluate("document.querySelectorAll('input,select,textarea').length"))
    await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());go('settings')");await shot('settings');print('errors',E);print(await g.evaluate("__calls.join()"));await b.close()
from playwright.async_api import async_playwright
asyncio.run(go())
