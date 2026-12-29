src=open('test_screens.py').read().split('SM=')[0]; exec(src)
from playwright.async_api import async_playwright
import copy
D['getStaffOne']=None
extra="""window.D=D;window.C=C;window.__log=[];
const E0={c:{id:'B-9',status:'شغّال',serviceType:'companion',shift:'24',startDate:'2026-12-01',endDate:'2027-01-20',ptName:'',reqName:'',reqPhone:'',staffId:''},fin:{total:0,paid:0,remaining:0,nextDueDate:'',nextDueAmount:0,lastPayDate:'',profit:0,staffOwed:0,staffPaid:0,staffLeft:0,schedule:[]},installments:[],payments:[],payouts:[],leaves:[],replacements:[],reports:[],calls:[],complaints:[],feedback:[],logs:[],staff:D.listStaff,busy:{}};C['B-9']=E0;
D.listLog=[];D.listUsers=[{id:'u1',name:'ياسين',username:'yasin',email:'a@b.c',active:'نعم'}];
"""
M=M.replace("let ok;",extra+"let ok,bad;").replace("withFailureHandler(){return this}","withFailureHandler(f){bad=f;return this}")
M=M.replace("__calls.push(a);","__calls.push(a);__log.push([a,JSON.parse(JSON.stringify(p||{}))]);if(window.__lost&&!/^(get|list)/.test(a)){const b=bad;return setTimeout(()=>b(new Error('النظام مش عم برد')),30)}")
M=M.replace("a==='getCase'?C[p.id]","a==='getCase'?C[p.id]:a==='getStaff'?{s:D.listStaff[0],cases:[{id:'B-1',ptName:'خالد',status:'شغّال'}],payouts:[],repl:[]}:a==='saveCase'?{id:p.c.id||'B-1'}:a==='saveStaff'?{id:'s1'}:a==='makeReceipt'?{url:'https://x.y/r',no:'R-1'}:a==='getFile'?{b64:'',mime:'image/png',name:'x'}")
M=M.rstrip()
assert M.endswith("}}}}"),M[-20:]
M=M[:-3]+""",expAdmin(t,a,p){const g=ok;__log.push(['exp:'+a,p]);setTimeout(()=>g({ok:true,data:a==='list'?{total:30,items:[{id:'x1',category:'نقل',date:'2026-12-20',amount:30,note:''}]}:true}),20)},officeAdmin(t,a,p){const g=ok;__log.push(['of:'+a,p]);setTimeout(()=>g({ok:true,data:a==='missing'?{today:'',cases:[{id:'B-1',ptName:'خالد',staffId:'s1'}]}:a==='sentList'?[]:{on:true,count:1,last:'2026-12-28 07:00'}}),20)},famAdmin(t,a,p){const g=ok;__log.push(['fam:'+a,p]);setTimeout(()=>g({ok:true,data:a==='get'?null:{code:'abc'}}),20)},staffAdmin(t,a,p){const g=ok;__log.push(['tq:'+a,p]);setTimeout(()=>g({ok:true,data:a==='get'?(window.__tq||null):a==='noteGet'?'':{phone:p.phone,code:'abc'}}),20)},appAdmin(t,a,p){const g=ok;setTimeout(()=>g({ok:true,data:{items:[{key:'k1',name:'رنا',type:'مرافق',area:'عمان',phone:'0790000001',exp:'2',date:'2026-12-01',extra:[['أ','ب']]}]}}),20)},logout(){}}}}"""
