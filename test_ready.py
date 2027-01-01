# فحص بطاقة «جاهزية عمّان والزرقاء» ببيانات وهمية: SYS=…/system/index.html python3 test_ready.py
import os,asyncio,json
PAGE='file://'+os.path.abspath(os.environ.get('SYS','index.html'))
src=open('test_screens.py').read().split('async def go():')[0]; exec(src)
def P(i,t,a,busy=None,act='نعم'): return dict(id=i,name='مثال '+i,type=t,area=a,phone='',active=act,busyCase=busy)
ST=[P('n1','ممرضة','عمّان - خلدا'),                       # ظاهرة ومتاحة
    P('n2','ممرضة','عمان'),                               # متاحة ومش ظاهرة
    P('m1','مرافق','الزرقاء - الرصيفة',busy='B-1'),       # ظاهر ومشغول
    P('m2','مرافق','الزرقا'),                             # بدون همزة
    P('o1','ممرض','إربد'),P('o2','ممرض','اربد - الحصن'),  # محافظة ثانية
    P('e1','مرافقة',''),P('e2','مرافقة','حي مش معروف'),   # فاضية ومش مفهومة
    P('x1','ممرضة','عمان',act='لا'),                      # مش فعّالة وظاهرة: ما بتنحسب
    P('y1','ممرض/ة','عمان')]                              # نوع قديم: ما بنخمّن رجل أو ست
ST+=[P('f%d'%i,'مرافقة','عَمَّان') for i in range(4)]      # 4 ظاهرات ومتاحات: بنعلن
ST+=[P('g%d'%i,'مرافقة','الزرقاء',busy='B-2' if i<2 else None) for i in range(6)]   # 4 متاحات و4 ظاهرات، بس 2 بس الاثنين مع بعض
SHOW={k:True for k in ['n1','m1','x1','o1','f0','f1','f2','f3','g0','g1','g2','g3']}
M=M+";D.listStaff=%s;"%json.dumps(ST)
MK="""window.__mk=[];window.__mode='ok';const _iv=setInterval(()=>{if(window.google&&google.script&&google.script.run&&!google.script.run.marketAdmin){const R=google.script.run;let ok2;const ws=R.withSuccessHandler;R.withSuccessHandler=function(f){ok2=f;return ws.call(this,f)};R.marketAdmin=function(t,a,p){__mk.push(a);const g=ok2,m=__mode;setTimeout(()=>g(m==='ok'?{ok:true,data:{show:%s,requests:[],clicks:[],week:{}}}:{ok:false,error:'Script function not found: marketAdmin'}),m==='ok'?250:20)};clearInterval(_iv)}},1)"""%json.dumps(SHOW)
R=[]
def ok(c,t,x=''): R.append(bool(c));print(('✅ ' if c else '❌ ')+t,x)
CELLS="Object.fromEntries([...document.querySelectorAll('#rdyIn td[data-r]')].map(e=>[e.dataset.r,[...e.querySelectorAll('.n3 b')].map(b=>b.textContent).concat(e.querySelector('.g').textContent.match(/\\d+/)[0],e.textContent.includes('ما بنعلن')&&e.classList.contains('low')?'X':'')]))"
async def go():
  async with async_playwright() as p:
    sh=os.environ.get('SHOT','/tmp')
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome");x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,locale='ar');g=await x.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(M);await g.add_init_script(MK);await g.goto(PAGE);await g.wait_for_timeout(900)
    await g.evaluate("go('staff')");await g.wait_for_selector('#sl [data-s]');await g.wait_for_timeout(300)
    wide=lambda: g.evaluate("Math.max(document.documentElement.scrollWidth,...[...document.querySelectorAll('#rdy,#rdy *')].map(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth?9999:0))")
    ok(await g.is_visible('#rdyB') and not await g.is_visible('#rdyIn'),'البطاقة مسكّرة أول ما تفتح الشاشة')
    bb=await g.evaluate("(()=>{const b=document.querySelector('#rdyB');return [b.className,b.offsetHeight]})()");ok('btn' in bb[0].split() and bb[1]>=44,'الزر بكلاس btn وارتفاعه 44',bb)
    await g.evaluate("__mk.length=0;__calls.length=0");await g.screenshot(path=sh+'/rd_closed.png')
    ok(await g.evaluate("__mk.length")==0,'وهي مسكّرة ما بتطلب إشي')
    await g.click('#rdyB');c=await g.evaluate(CELLS);ok(c['ممرضة-amman'][1]=='…','لحد ما يوصل «ظاهر» بيطلع …',c['ممرضة-amman'])
    await g.wait_for_timeout(600);c=await g.evaluate(CELLS);print(c)
    # [بالطاقم، ظاهر، متاح، الهدف، ما بنعلن]
    W={'ممرضة-amman':['2','1','2','10','X'],'ممرضة-zarqa':['0','0','0','5','X'],'ممرض-amman':['0','0','0','8','X'],'ممرض-zarqa':['0','0','0','4','X'],
       'مرافقة-amman':['4','4','4','14',''],'مرافقة-zarqa':['6','4','4','7','X'],'مرافق-amman':['0','0','0','8','X'],'مرافق-zarqa':['2','1','1','4','X']}
    for k in W: ok(c.get(k)==W[k],'خانة '+k,c.get(k))
    ok(len(c)==8,'8 خانات')
    o=await g.inner_text('#rdyOut');ok('محافظة ثانية: 2' in o and 'مش مفهومة: 2' in o and 'نوعه مش محدد: 1' in o,'السطر اللي تحت',o)
    ok(await g.evaluate("JSON.stringify([__mk,__calls])")=='[["get"],[]]','بس نفس الطلب الموجود (قراءة)، مرة وحدة',await g.evaluate("JSON.stringify([__mk,__calls])"))
    ok(await wide()<=390,'مفتوحة: بدون عرض زايد على 390',await wide());await g.screenshot(path=sh+'/rd_open.png')
    await g.evaluate("l=>paintStaff(l)",ST);await g.wait_for_timeout(500);ok(await g.is_visible('#rdyIn table'),'تحديث الشاشة ما بيسكّرها')
    await g.click('#rdyB');ok(not await g.is_visible('#rdyIn'),'كبسة ثانية بتسكّرها')
    await g.evaluate("__mode='bad'");await g.click('#rdyB');await g.wait_for_timeout(300);c=await g.evaluate(CELLS)
    ok(all(v[1]=='—' for v in c.values()),'بدون «ظاهر»: بيطلع —')
    ok(c['مرافقة-amman']==['4','—','4','14',''] and c['ممرضة-amman']==['2','—','2','10','X'],'باقي الأرقام شغّالة')
    ok('ما قدرنا نعرف مين ظاهر' in await g.inner_text('#rdyIn') and await g.locator('#sl [data-s]').count()==len(ST),'بيقول إنه ما عرف، والطاقم ظاهر')
    await g.screenshot(path=sh+'/rd_fail.png')
    await g.set_viewport_size({"width":360,"height":740});ok(await wide()<=360,'وعلى 360 كمان بدون عرض زايد',await wide())
    await g.click('#rdyB');await g.evaluate("__mode='ok'");await g.click('#rdyB');await g.evaluate("go('dash')");await g.wait_for_timeout(700)
    ok(not await g.query_selector('#rdy'),'الطلوع من الشاشة قبل ما يوصل الرد ما بيخرّب إشي')
    ok(not E,'بدون أخطاء',E);await b.close()
asyncio.run(go());print('النتيجة:','كله نجح' if all(R) else 'في فشل');exit(0 if all(R) else 1)
