# فحص التطبيق (PWA): تنزيل، كاش، بدون نت، رجوع، خلوص الجلسة. سيرفر محلي وباك إند وهمي، ولا طلب بيطلع على النت.
# التشغيل: SYS=/path/to/system/index.html python3 test_app.py
import os,json,asyncio,threading,functools,http.server
src=open('test_screens.py').read().split('\nasync def go')[0]; exec(src)
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(os.environ['SYS'])))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
H.extensions_map['.webmanifest']='application/manifest+json'
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/system/'
auth=[True]; up=[True]; calls=[]; outside=[]; bad=[]
def ck(n,v):
    print('✅' if v else '❌',n)
    if not v: bad.append(n)
async def back(route):
    b=json.loads(route.request.post_data); calls.append(b); h={'Access-Control-Allow-Origin':'*'}
    if not up[0]: return await route.abort()
    if b['fn']=='login': r=dict(ok=True,token='x')
    elif b['fn']!='api': r=dict(ok=True)
    elif not auth[0]: r=dict(ok=False,auth=True,error='سجّل دخول من جديد')
    else:
        a,p=b['args'][1:3]; r=dict(ok=True,data=C[p['id']] if a=='getCase' else {'id':'B-1'} if a=='saveCase' else dict(s=D['listStaff'][0],cases=[],payouts=[],repl=[]) if a=='getStaff' else D.get(a,[]))
    await route.fulfill(headers=h,json=r)
async def other(route):
    u=route.request.url
    if u.startswith(U.rsplit('/system',1)[0]): return await route.continue_()
    outside.append(u); await route.abort()
async def go():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar',is_mobile=True,has_touch=True); await x.route('**/*',other); await x.route('https://script.google.com/**',back)
    g=await x.new_page(); E=[]; g.on('pageerror',lambda e:E.append(str(e))); W=lambda t=400: g.wait_for_timeout(t)
    dlg=[True]; seen=[]
    async def od(d): seen.append(d.message); await (d.accept() if dlg[0] else d.dismiss())
    g.on('dialog',od)
    H2=lambda: g.evaluate("(document.querySelector('#app h2')||{}).textContent||''")
    async def PIN(times=1):
      for _ in range(times):
        await g.wait_for_selector('#lock .pad'); await W(150)
        for d in '2468': await g.tap(f'#lock .pad button[data-d="{d}"]')
        await W(250)
    await g.goto(U); await g.fill('#lu','a'); await g.fill('#lp','b'); await g.click('#lb'); await PIN(2); await g.wait_for_selector('[data-q]')
    await g.evaluate("navigator.serviceWorker.ready"); await W(800)
    c=await x.new_cdp_session(g)
    m=await c.send('Page.getAppManifest'); ck('ملف التطبيق سليم',not m['errors'] and m['url'].endswith('/system/manifest.webmanifest'))
    i=await c.send('Page.getInstallabilityErrors'); i=[e for e in i['installabilityErrors'] if e['errorId']!='in-incognito']; ck('قابل للتنزيل '+str(i or ''),not i)
    # رجوع
    await g.tap('.item[data-c="B-1"]'); await g.wait_for_selector('#edit'); await g.tap('[data-t="team"]'); await g.tap('[data-t="sum"]')
    await g.tap('#toStaff'); await W(); ck('فتح الطاقم','سامر' in await H2())
    await g.go_back(); await W(); ck('رجوع من الطاقم للحالة','أبو خالد' in await H2())
    await g.tap('#edit'); await g.wait_for_selector('#save'); await g.fill('[data-k="notes"]','مثال'); dlg[0]=False
    await g.go_back(); await W(); ck('رجوع ونموذج مش محفوظ: بيسأل وبيضل',len(seen)==1 and await g.input_value('[data-k="notes"]')=='مثال')
    dlg[0]=True; await g.tap('#save'); await W(700); ck('بعد الحفظ بترجع الحالة','أبو خالد' in await H2() and len(seen)==1)
    await g.go_back(); await W(); ck('رجوع للرئيسية مش للنموذج','أهلاً' in await H2())
    await g.tap('[data-q="B-1"]'); await g.wait_for_selector('#wt'); await g.go_back(); await W(); ck('رجوع بيسكّر النافذة بس',await g.locator('.modal-bg').count()==0 and 'أهلاً' in await H2())
    for v in('cases','staff','settings'): await g.tap(f'nav [data-v="{v}"]'); await W(200)
    await g.screenshot(path='p_settings.png'); ck('زر التنزيل ظاهر',await g.locator('#dl').count()==1)
    await g.go_back(); await W(); ck('رجوع للطاقم','الطاقم' in await H2())
    await g.tap('nav [data-v="dash"]'); await W(); ck('الرئيسية','أهلاً' in await H2())
    await g.go_back(); await W(200); ck('رجوع من الرئيسية: تنبيه ومش تسكير',U in g.url and await g.locator('.toast',has_text='اكبس رجوع').count()==1)
    await g.tap('.fab'); await g.wait_for_selector('#save'); await g.tap('#cancel'); await W(); ck('رجوع من حالة جديدة','أهلاً' in await H2())
    # الحالات: الرجوع لنفس المكان
    await g.tap('nav [data-v="cases"]'); await W(); await g.tap('[data-c="B-2"]'); await W(); await g.tap('text=→ الحالات'); await W(); ck('زر → الحالات',await H2()=='الحالات'); await g.go_back(); await W(); ck('وبعده الرئيسية','أهلاً' in await H2())
    # الكاش
    await g.reload(); await PIN(); await g.wait_for_selector('[data-q]')
    k=await g.evaluate("(async()=>{const o=[];for(const n of await caches.keys())for(const r of await(await caches.open(n)).keys()){const t=await(await caches.match(r)).text();o.push([r.url,/أبو خالد|أم علي|سامر|0790000000|0791111111/.test(t)])}return o})()")
    print('\n'.join('   '+a[0].split('/',3)[3] for a in k)); ck('الكاش: ملفات الواجهة بس، ولا بيانات',len(k)>=12 and all(a[0].startswith(U.rsplit('/system',1)[0]) and not a[1] for a in k))
    st=await g.evaluate("JSON.stringify([Object.keys(localStorage),history.state])"); print('   المحفوظ على الجهاز:',st); ck('سجل المتصفح رقم بس','B-' not in st)
    ck('ولا طلب لجهة خارجية',not outside); print('  ',outside[:3])
    # بدون نت
    # بدون نت واللي انفتح قبل: آخر معلومات مع تنبيه، ولما يرجع النت بتتحدّث لحالها (29/12)
    await g.tap('nav [data-v="cases"]'); await W(); await g.tap('nav [data-v="dash"]'); await W(); await x.set_offline(True); up[0]=False; await g.tap('nav [data-v="cases"]'); await W()
    ck('بدون نت: آخر معلومات مع تنبيه',await g.locator('#cl [data-c]').count()>0 and await g.locator('.toast',has_text='آخر معلومات').count()>0)
    up[0]=True; q=len(calls); await x.set_offline(False); await W(900); ck('رجع النت: اتحدّثت لحالها',len(calls)>q and await H2()=='الحالات'); await g.tap('nav [data-v="dash"]'); await W(); await g.evaluate('memClear()')
    await x.set_offline(True); up[0]=False; await g.tap('nav [data-v="cases"]'); await g.wait_for_selector('#again'); await g.screenshot(path='p_offline.png')
    ck('انقطع النت: رسالة عربية','ما في نت، جرّب بعد شوي' in await g.inner_text('#app'))
    up[0]=True; await x.set_offline(False); await W(900); ck('رجع النت: بيكمّل لحاله على نفس الشاشة',await H2()=='الحالات')
    await x.set_offline(True); up[0]=False; await g.reload(); await PIN(); await g.wait_for_selector('#again'); ck('فتح التطبيق بدون نت: رسالة مش شاشة بيضا','ما في نت' in await g.inner_text('#app'))
    up[0]=True; await x.set_offline(False); 
    if await g.locator('#again').count(): await g.tap('#again')
    await W(900); ck('زر جرّب كمان مرة','أهلاً' in await H2())
    # خلوص الجلسة
    auth[0]=False; await g.tap('nav [data-v="cases"]'); await W(700); ck('خلصت الجلسة: شاشة الدخول بتضل',await g.locator('#lb').count()==1); auth[0]=True
    await g.screenshot(path='p_login.png'); await g.go_back(); await W(200); ck('رجوع من الدخول ما بيخرّب',await g.locator('#lb').count()==1)
    await g.fill('#lu','a'); await g.fill('#lp','b'); await g.tap('#lb'); await W(700); ck('دخول من جديد','أهلاً' in await H2())
    ck('بدون أخطاء '+str(E or ''),not E); await x.close()
    # آيفون: شرح التنزيل + النوتش
    x=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=1.3,locale='ar',user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1'); await x.route('**/*',other); await x.route('https://script.google.com/**',back)
    await x.add_init_script("localStorage.setItem('bt','x');if(!localStorage.getItem('pin'))localStorage.setItem('pin',JSON.stringify({s:'tsalt',h:'e4fa291a0962f4ca7d7b562c09ee1bd70ccdfc5535988085596cd85602a5e055'}));setInterval(()=>{const L=document.getElementById('lock');if(L&&!window.__manualPin&&!L.__t){L.__t=1;setTimeout(()=>['1','3','5','7'].forEach(d=>[...L.querySelectorAll('.pad button')].find(b=>b.textContent===d).click()),0)}},40)"); g=await x.new_page(); await g.goto(U); await g.wait_for_selector('[data-q]'); await g.evaluate("go('settings')"); await g.click('#dl'); await g.wait_for_timeout(300); await g.screenshot(path='p_ios.png'); ck('شرح الآيفون','Safari' in await g.inner_text('.modal'))
    await g.evaluate("document.querySelector('.modal-bg').remove();document.documentElement.style.setProperty('--st','47px');document.documentElement.style.setProperty('--sb','34px');go('form')"); await g.wait_for_selector('#save'); await g.screenshot(path='p_notch.png')
    await x.close()
    # داخل التطبيق: الزر مختفي
    x=await b.new_context(viewport={"width":390,"height":844}); await x.route('**/*',other); await x.route('https://script.google.com/**',back); await x.add_init_script("localStorage.setItem('bt','x');if(!localStorage.getItem('pin'))localStorage.setItem('pin',JSON.stringify({s:'tsalt',h:'e4fa291a0962f4ca7d7b562c09ee1bd70ccdfc5535988085596cd85602a5e055'}));setInterval(()=>{const L=document.getElementById('lock');if(L&&!window.__manualPin&&!L.__t){L.__t=1;setTimeout(()=>['1','3','5','7'].forEach(d=>[...L.querySelectorAll('.pad button')].find(b=>b.textContent===d).click()),0)}},40);Object.defineProperty(navigator,'standalone',{value:true})")
    g=await x.new_page(); await g.goto(U); await g.wait_for_selector('[data-q]'); await g.evaluate("go('settings')"); await g.wait_for_timeout(200); ck('داخل التطبيق زر التنزيل مختفي',await g.locator('#dl').count()==0)
    await b.close(); print('النتيجة:','كله نجح' if not bad else 'فشل: '+', '.join(bad)); raise SystemExit(bool(bad))
asyncio.run(go())
