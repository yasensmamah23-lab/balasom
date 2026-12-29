// قفل الأمان (Guard.gs): node apps-script/harness_guard.js — بيانات وهمية
process.chdir(__dirname);
const fs=require('fs'),vm=require('vm');let h=fs.readFileSync('harness_staff.js','utf8');h=h.slice(0,h.indexOf("const H = ["));
eval(h.replace(/const dir = __dirname;/,"const dir='.';").replace(/const (sheets|props|cache|ctx) /g,'var $1 '));
let bad=0;const ck=(n,v,x)=>{if(!v)bad++;console.log((v?'✅ ':'❌ ')+n,v?'':JSON.stringify(x))};
const H=['id','status','ptName','reqPhone','reqPhone2','serviceType','shift','startDate','endDate','total','staffId','staffPay','contractStatus'];
const C=(id,st,name,ph,staff,ph2)=>[id,st,name,ph,ph2||'','companion','24','2026-12-01','2026-12-30','500',staff,'300','موقّع'];
sheets['Cases']=new Sheet('Cases',[H,C('B1005','شغّال','غيره','0790000005','s2'),C('B1006','شغّال','قديم','0790000006','s1')]);
for(const n of['Installments','Payments','Leaves'])sheets[n]=new Sheet(n,[['id','caseId','dueDate','amount','date','familyCharge','subPay']]);
sheets['Log']=new Sheet('Log',[['ts','user','action','entity','entityId','detail']]);
sheets['Staff']=new Sheet('Staff',[['id','name','phone','type','active'],['s1','منى','+962791111111','مرافق','نعم'],['s2','رنا','0792222222','مرافق','نعم']]);
sheets['تقارير الممرضين']=new Sheet('x',[['Timestamp','رقم الحالة','تاريخ التقرير','التقييم العام']]);
const R=x=>{const v=vm.runInContext('JSON.stringify('+x+')',ctx);return v===undefined?undefined:JSON.parse(v)};
// 1) رقم الحالة
R("famAdmin('office','set',{caseId:'B1006',nid:'9000000001',pw:'secret1'})");let t=R("familyLogin('9000000001','secret1')").token;ck('الأهل بيدخلوا على حالتهم',!!t);
R("staffAdmin('office','noteSet',{caseId:'B1006',note:'قديمة'})");const inv=R("famAdmin('office','invite',{caseId:'B1006',nid:'9000000001'})").data.code;
sheets['Cases'].rows=sheets['Cases'].rows.filter(r=>r[0]!=='B1006');R("caseGone_('B1006')");
const n=R('nextCaseNo_()');ck('رقم الحالة المحذوفة ما بينعاد',n===1007,n);
sheets['Cases'].rows.push(C('B1006','شغّال','لو انعاد غصب','0790000009','s1'));   // حتى لو انعاد الرقم بأي طريقة
ck('دخول الأهل القديم وقف',!R("familyLogin('9000000001','secret1')").ok);ck('جلستهم القديمة وقفت',!R("familyGet('"+t+"')").ok);ck('رابط التسجيل القديم وقف',!R("familyInvite('"+inv+"')").ok);ck('ملاحظة المرافق انمسحت',R("staffAdmin('office','noteGet',{caseId:'B1006'})").data==='');
ck('الرقم اللي بعده 1008',R('nextCaseNo_()')===1008);
delete props.LAST_CASE;sheets['Log'].rows.push(['','','حذف حالة','Cases','B1030','']);ck('حالة انحذفت قبل التصليح: بنعرفها من السجل',R('nextCaseNo_()')===1031);
sheets['Cases'].rows=[H,C('B1006','شغّال','أم فلان','0790000006','s1')];
// 2) تغيير الرقم
ck('رمز للمرافق',R("staffAdmin('office','set',{staffId:'s1',pin:'482913'})").ok,R("staffAdmin('office','set',{staffId:'s1',pin:'482913'})"));let k=R("staffLogin('0791111111','482913')").token;ck('المرافق بيدخل',!!k);
ck('نفس الرقم بشكل ثاني ما بيوقّف',R("staffPhoneSync_('s1','00962791111111','y')")===false&&R("staffGet('"+k+"')").ok);
sheets['Staff'].rows[1][2]='0799999999';ck('تغيّر الرقم: انوقف',R("staffPhoneSync_('s1','0799999999','y')")===true);
ck('الرقم القديم ما بيدخل',!R("staffLogin('0791111111','482913')").ok);ck('والجلسة المفتوحة طلعت',!R("staffGet('"+k+"')").ok);
let v=R("staffAdmin('office','invite',{staffId:'s1'})");ck('رابط جديد للرقم الجديد',v.ok&&v.data.phone==='0799999999',v);ck('والرمز القديم ما بيشتغل عليه',!R("staffLogin('0799999999','482913')").ok);
// 3) القفل
v=R("staffAdmin('office','invite',{staffId:'s1',phone:'0798888888'})");ck('رقم غير اللي بالملف: مرفوض',!v.ok&&/ملفه/.test(v.error),v);
sheets['Cases'].rows[1][3]='';v=R("staffAdmin('office','invite',{staffId:'s1'})");ck('رقم الأهل فاضي: ما في رابط',!v.ok&&/فاضي/.test(v.error),v);v=R("famAdmin('office','invite',{caseId:'B1006',nid:'9000000001'})");ck('ولا للأهل',!v.ok&&/فاضي/.test(v.error),v);
sheets['Cases'].rows[1][3]='+962 79 999 9999';v=R("staffAdmin('office','invite',{staffId:'s1'})");ck('رقم المرافق = رقم الأهل: ما في رابط',!v.ok&&/رقم الأهل/.test(v.error),v);v=R("famAdmin('office','invite',{caseId:'B1006',nid:'9000000001'})");ck('ولا رابط أهل لرقم مرافق',!v.ok&&/منى/.test(v.error),v);
sheets['Cases'].rows[1][3]='0790000006';sheets['Cases'].rows[1][4]='0799999999';ck('ولا إذا هو رقم الطوارئ',!R("staffAdmin('office','invite',{staffId:'s1'})").ok);sheets['Cases'].rows[1][4]='';
ck('الأرقام صح: الرابط بينعمل',R("staffAdmin('office','invite',{staffId:'s1'})").ok&&R("famAdmin('office','invite',{caseId:'B1006',nid:'9000000001'})").ok);ck('وقف الدخول بيشتغل حتى لو الرقم فاضي',(sheets['Cases'].rows[1][3]='',R("famAdmin('office','off',{caseId:'B1006'})").ok));
// 4) الحفظ مرتين (زي doPost)
let saves=0;ctx.SAVE=ok=>{saves++;return ok?{ok:true,data:{id:'P'+saves}}:{ok:false,error:'x'}};
vm.runInContext("function POST(req,ok){const hit=ridStart_(req);if(hit)return hit;let out=SAVE(ok);return JSON.stringify(ridEnd_(out))}",ctx);
const P=(rid,ok=true,tok='tok-aaaaaaaaaaaa')=>JSON.parse(ctx.POST({rid,args:[tok]},ok)),r1='11111111-2222-3333-4444-555555555555';
const a=P(r1),b=P(r1);ck('نفس الحفظ مرتين: انسجّل مرة وحدة بنفس الجواب',saves===1&&a.data.id===b.data.id,[saves,a,b]);P('99999999-2222-3333-4444-555555555555');ck('حفظ ثاني فعلي بينسجّل',saves===2);
P('22222222-2222-3333-4444-555555555555',false);P('22222222-2222-3333-4444-555555555555');ck('إذا فشل الأول، الثاني بينفّذ',saves===4);P(undefined);P(undefined);ck('بدون rid: زي قبل',saves===6);
P(r1,true,'tok-bbbbbbbbbbbb');ck('حساب ثاني ما بياخد جواب غيره',saves===7);
cache['RID_33333333-2222-3333-4444-555555555555_tok-aaaaaaaa']='RUN';ck('الأول لسا ماشي: بينتظر وما بيسجّل',P('33333333-2222-3333-4444-555555555555').pending===true&&saves===7);
console.log('النتيجة:',bad?bad+' فشلوا':'كله نجح');process.exit(bad?1:0);
