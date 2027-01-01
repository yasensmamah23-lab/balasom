# فحص كشف الحساب: كشف حالة، كشف كامل، والصورة (بيانات وهمية)
import os,asyncio,json,copy,base64
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
exec(open('test_screens.py').read().split('\nasync def go')[0])
from playwright.async_api import async_playwright
# (اسم، حالة، مطلوب، مدفوع، أجرة، مصروف للطاقم)
L=[('مريض تجربة أ','شغّال',520,520,400,200),('مريض تجربة ب','شغّال',315,210,262.5,175),('مريض تجربة ج','منتهي',120,120,90,90),('مريض تجربة د','شغّال',300,300,200,200),('مريض تجربة هـ','شغّال',600,300,450,230),('مريض تجربة و','منتهي',105,105,70,70),('مريض اسمه طويل كثير كثير عشان نفحص القص','منتهي',20,20,10,10),('مريض تجربة ح','منتهي',60,60,40,40),('ملغية بدون دفع','ملغي',100,0,0,0),('استفسار','استفسار',0,0,0,0)]
B=C['B-1'];NC={};NL=[]
for i,(nm,st,t,pd,ow,sp) in enumerate(L):
  k=f'B-{i+1}';d=copy.deepcopy(B);d['c'].update(id=k,ptName=nm,status=st,serviceType='companion',shift='24',startDate='2026-12-14',endDate='2027-01-13',staffId='s1');d['staff']=D['listStaff']
  d['fin']=dict(total=t,paid=pd,remaining=t-pd,nextDueDate='',nextDueAmount=0,lastPayDate='',profit=t-ow,staffOwed=ow,staffPaid=sp,staffLeft=ow-sp,schedule=[dict(dueDate='2026-12-14',amount=pd,left=0)]+([dict(dueDate='2027-01-04',amount=t-pd,left=t-pd)] if t>pd else []))
  d['payments']=[dict(id='p1',amount=pd,date='2026-12-14',method='كليك')] if pd else [];d['payouts']=[dict(id='o1',amount=sp,date='2026-12-20',staffId='s1')] if sp else [];d['leaves']=[dict(id='l1',date='2026-12-25',subStaffId='s1',subPay=15)] if i==0 else [];NC[k]=d
  NL.append(dict(id=k,ptName=nm,status=st,total=t,paid=pd,remaining=t-pd,serviceType='companion',shift='24'))
EX='Object.assign(C,%s);D.listCases=%s;window.__D=D;window.__C=C;'%(json.dumps(NC),json.dumps(NL))
M=M.replace('let ok;',EX+'let ok,bad;').replace('withFailureHandler(){return this}','withFailureHandler(f){bad=f;return this}').replace('__calls.push(a);','__calls.push(a);if(window.__fail&&a==="getCase"&&p.id===window.__fail){const b=bad;return setTimeout(()=>b(new Error("ما في نت")),30)}')
R=[]
def ok(n,c,x=''): R.append(bool(c));print(('✅ ' if c else '❌ ')+n,x if not c else '')
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in (390,360):
      x=await b.new_context(viewport={'width':w,'height':844},device_scale_factor=2,locale='ar',accept_downloads=True);g=await x.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
      await g.add_init_script(M);await g.goto(PAGE);await g.wait_for_timeout(900)
      over=lambda:g.evaluate('document.documentElement.scrollWidth-innerWidth')
      await g.evaluate("go('cases')");await g.wait_for_timeout(400);await g.screenshot(path=f'st_cases{w}.png')
      await g.click('#stAll');await g.wait_for_timeout(900);t=await g.inner_text('#app')
      ok(f'{w}: الحالية: شغّالة أو عليها ضايل بس','الحالية (4)' in t and 'الكل (8)' in t,t[:200])
      await g.click('[data-a="1"]');ft=await g.evaluate("[...document.querySelectorAll('.stt .ft')].map(r=>[...r.cells].map(c=>c.textContent))")
      ok(f'{w}: المجاميع صح',ft==[['المجموع','2,040','1,635','405'],['المجموع','1,522.5','1,015','507.5','517.5']],ft)
      ok(f'{w}: الملغي بدون دفع والاستفسار مش بالكشف','ملغية' not in await g.inner_text('#app'))
      ok(f'{w}: بدون عرض زايد',await over()<=0);await g.screenshot(path=f'st_all{w}.png',full_page=True)
      await g.click('#stI');await g.wait_for_selector('#stD');await g.wait_for_timeout(300)
      async with g.expect_download() as dl: await g.click('#stD')
      dd=await dl.value;await dd.save_as(f'st_img_all{w}.png');ok(f'{w}: الصورة بتنزل PNG',dd.suggested_filename.endswith('.png') and open(f'st_img_all{w}.png','rb').read(4)==b'\x89PNG',dd.suggested_filename)
      await g.screenshot(path=f'st_modal{w}.png')
      await g.go_back();await g.wait_for_timeout(300);ok(f'{w}: الرجوع بيسكّر النافذة',await g.evaluate("!document.querySelector('.modal-bg')&&S.view==='stmtAll'"))
      await g.click('tr[data-c="B-2"]');await g.wait_for_timeout(600);t=await g.inner_text('#app')
      ok(f'{w}: كشف حالة','105' in t and '87.5' in t and '52.5' in t and 'دفعات ضايلة' in t,t);ok(f'{w}: كشف حالة بدون عرض زايد',await over()<=0);await g.screenshot(path=f'st_one{w}.png',full_page=True)
      await g.evaluate("S.caseTab='sum';go('case','B-1')");await g.wait_for_timeout(700);await g.screenshot(path=f'st_case{w}.png');await g.click('#stOneB');await g.wait_for_timeout(600)
      ok(f'{w}: زر الكشف من ملف الحالة',await g.evaluate("S.view==='stmt'") and 'البدائل' in await g.inner_text('#app'))
      await g.click('#stI');await g.wait_for_selector('#stD')
      async with g.expect_download() as dl: await g.click('#stD')
      await (await dl.value).save_as(f'st_img_one{w}.png');await g.evaluate("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())")
      await g.evaluate("__fail='B-3';go('stmtAll')");await g.wait_for_timeout(900);t=await g.inner_text('#app')
      ok(f'{w}: إذا حالة ما وصلت، ما بيعرض كشف ناقص','ما في نت' in t and 'المجموع' not in t,t);await g.evaluate("__fail=null");await g.click('#again');await g.wait_for_timeout(900);ok(f'{w}: جرّب كمان مرة','المجموع' in await g.inner_text('#app'))
      await g.evaluate("__C['B-4'].fin.paid=350;__C['B-4'].fin.remaining=-50;go('cases')");await g.wait_for_timeout(300);await g.click('#stAll');await g.wait_for_timeout(900);t=await g.inner_text('#app')
      ok(f'{w}: دفعة زيادة بتنبّه','أكبر من المطلوب عند: مريض تجربة د' in t)
      ok(f'{w}: ولا حفظ انبعت',not [c for c in await g.evaluate('__calls') if not c.startswith(('get','list'))]);ok(f'{w}: بدون أخطاء',not E,E);await x.close()
    print('النتيجة:','كله نجح' if all(R) else 'في فشل');await b.close()
asyncio.run(go())
