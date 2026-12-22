// فحص Applicants.gs ببيانات وهمية: node apps-script/harness_app.js
const fs=require('fs'),vm=require('vm');
function Sheet(name,rows){this.name=name;this.rows=rows||[]}
Sheet.prototype.getDataRange=function(){const s=this;return{getDisplayValues:()=>s.rows.map(r=>r.map(String))}};
Sheet.prototype.getRange=function(r,c){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>s.rows[r-1+i][c-1+j]=x)});return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={};const ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n,[]))};
const props={};let logs=[];
const FORM=[['طابع زمني','الاسم الكامل','رقم الهاتف (واتساب)','الرقم الوطني','الوظيفة المتقدم لها','منطقة السكن','سنوات الخبرة','صورة الهوية'],
 ['10/12/2026 09:00:00','متقدم أ','٠٧٩١١١١١١١','9999999999','مرافق/ة','طبربور','3','https://drive.google.com/x'],
 ['15/12/2026 09:00:00','متقدمة ب','0782222222','8888888888','ممرض/ة قانوني/ة','الهاشمي','5',''],
 ['20/12/2026 09:00:00','متقدم أ','0791111111','9999999999','مرافق/ة','ماركا','4',''],
 ['21/12/2026 09:00:00','','','','','','',''],
 ['22/12/2026 09:00:00','متقدم ج','0773333333','','أخرى','الزرقاء','','']];
const ctx={console,Date,JSON,Math,String,Number,Object,Error,
 LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 ss_:()=>ss,props_:()=>({getProperty:k=>props[k]||null}),now_:()=>'2026-12-22 12:00',log_:(...a)=>logs.push(a),
 settings_:()=>({staffSheet:'FORM'}),
 formRows_:ref=>{if(ref!=='FORM')throw new Error('ref');const h=FORM[0];return FORM.slice(1).map((r,i)=>{const o={_row:i+2};h.forEach((k,j)=>o[k]=r[j]);return o})},
 readAll_:n=>n==='Staff'?[{id:'s1',name:'قديم',phone:'+962 78 222 2222'}]:[],
 auth_:t=>{if(t!=='office')throw new Error('AUTH');return{username:'yaseen'}},
 appendText_:(sh,v)=>sh.rows.push(v.map(String))};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(__dirname+'/Applicants.gs','utf8'),ctx);
let ok=true;const t=(n,c,x)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n,x===undefined?'':JSON.stringify(x))};
t('بدون جلسة مرفوض',ctx.appAdmin('bad','list').auth);
const L=ctx.appAdmin('office','list');t('list ok',L.ok,L.error);
const I=L.data.items,C=L.data.cols;
t('الأعمدة انعرفت لحالها',C.name==='الاسم الكامل'&&C.phone==='رقم الهاتف (واتساب)'&&C.type==='الوظيفة المتقدم لها'&&C.area==='منطقة السكن'&&C.exp==='سنوات الخبرة'&&C.date==='طابع زمني',C);
t('3 متقدمين (المكرر واحد، والفاضي ما بيطلع)',I.length===3,I.map(x=>x.name));
t('الأحدث أول',I[0].name==='متقدم ج'&&I[0].date==='2026-12-22');
const a=I.find(x=>x.name==='متقدم أ');t('المكرر: آخر تسجيل (ماركا)',a.area==='ماركا'&&a.key==='P791111111');
t('النوع: مرافق/ممرض',a.type==='مرافق'&&I.find(x=>x.name==='متقدمة ب').type==='ممرض'&&I[0].type==='');
t('اللي رقمه بالطاقم معلّم',I.find(x=>x.name==='متقدمة ب').staffId==='s1');
const s=JSON.stringify(L.data);t('الرقم الوطني والصور ما بيطلعوا',!/9999999999|8888888888|drive\.google/.test(s));
t('مش مناسب',ctx.appAdmin('office','hide',{key:a.key}).ok&&ctx.appAdmin('office','list').data.items.find(x=>x.key===a.key).hidden);
t('رجّعه',ctx.appAdmin('office','unhide',{key:a.key}).ok&&!ctx.appAdmin('office','list').data.items.find(x=>x.key===a.key).hidden);
t('ورقة المخفيين فيها المفتاح بس',sheets.ApplicantsHidden.rows.length===2&&!JSON.stringify(sheets.ApplicantsHidden.rows).includes('متقدم'));
t('مفتاح غلط مرفوض',!ctx.appAdmin('office','hide',{key:'x;1'}).ok);
t('أمر غريب مرفوض',!ctx.appAdmin('office','delete',{}).ok);
t('شيت الفورم ما انلمس',FORM.length===6&&FORM[1][1]==='متقدم أ');
console.log(ok?'النتيجة: كله نجح':'في فشل');process.exit(ok?0:1);
