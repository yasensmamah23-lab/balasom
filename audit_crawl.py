exec(open('audit_base.py').read())
BAD="""()=>{const t=document.body.innerText;const o=[];for(const w of ['undefined','NaN','[object','null','Invalid'])if(t.includes(w)){const i=t.indexOf(w);o.push(w+': …'+t.slice(Math.max(0,i-40),i+30).replace(/\\n/g,' ')+'…')}document.querySelectorAll('textarea,input').forEach(e=>{if(/undefined|NaN|\\[object|null/.test(e.value))o.push('خانة: '+e.value.slice(0,120))});document.querySelectorAll('a[href]').forEach(a=>{if(/undefined|NaN/.test(a.href))o.push('رابط: '+a.href.slice(0,80))});const ov=document.documentElement.scrollWidth-innerWidth;if(ov>1)o.push('عرض زايد '+ov);const m=document.querySelector('.modal');if(m&&m.scrollWidth-m.clientWidth>1)o.push('نافذة عرضها زايد '+(m.scrollWidth-m.clientWidth));return o}"""
VIEWS=[('الرئيسية',"go('dash')"),('الحالات',"go('cases')"),('الطاقم',"go('staff')"),('شخص',"go('staffOne','s1')"),('متقدمين',"go('apps','')"),('مصاريف',"go('exp','2026-12')"),('إعدادات',"go('settings')"),('نموذج جديد',"go('form')")]
for cid in('B-1','B-9'):
  for t in('sum','pt','pay','team','rep','fu','log'): VIEWS.append((f'{cid}/{t}',f"S.caseTab='{t}';go('case','{cid}')"))
VIEWS.append(('تعديل B-1',"S.caseTab='sum';go('case','B-1')||1;setTimeout(()=>document.querySelector('#edit').click(),200)"))
async def go():
  tot=0; seen={}; per={}
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for W_ in (390,320):
      x=await b.new_context(viewport={"width":W_,"height":800},locale='ar'); g=await x.new_page(); E=[]
      g.on('pageerror',lambda e:E.append(str(e)[:160])); g.on('dialog',lambda d:asyncio.ensure_future(d.accept('سبب'))); x.on('page',lambda q:asyncio.ensure_future(q.close()) if q!=g else None)
      await x.route('http**',lambda r:r.abort())
      await g.add_init_script(M); await g.goto(PAGE); await g.wait_for_timeout(900)
      for name,js in VIEWS:
        async def openv():
          await g.evaluate("document.querySelectorAll('.modal-bg,.toast').forEach(e=>e.remove());S.dirty=false;1"); await g.evaluate(js+";1"); await g.wait_for_timeout(320 if 'تعديل' not in name else 500)
        await openv(); 
        for q in await g.evaluate(BAD): seen.setdefault((name,'فتح',q),W_)
        n=await g.evaluate("document.querySelectorAll('#app button,#app [data-c],#app [data-s],#app a[href=\"#\"]').length")
        for i in range(min(n,60)):
          await openv(); E.clear()
          lab=await g.evaluate(f"""(()=>{{const e=document.querySelectorAll('#app button,#app [data-c],#app [data-s],#app a[href="#"]')[{i}];if(!e||!e.offsetParent||e.disabled||e.id==='lo')return null;const l=(e.textContent||'').trim().slice(0,30);e.click();return l}})()""")
          if lab is None: continue
          tot+=1; per[name]=per.get(name,0)+1; await g.wait_for_timeout(110)
          for q in list(E): seen.setdefault((name,lab,'خطأ برمجي: '+q),W_)
          for q in await g.evaluate(BAD): seen.setdefault((name,lab,q),W_)
      await x.close()
    await b.close()
  print('كبسات:',tot,per); [print(v,*k,sep=' | ') for k,v in seen.items()]
asyncio.run(go())
