// فحص Office.gs ببيانات وهمية: node apps-script/harness_office.js
const fs=require('fs'),vm=require('vm');
function Sheet(name,rows){this.name=name;this.rows=rows||[]}
Sheet.prototype.getDataRange=function(){const s=this;return{getDisplayValues:()=>s.rows.map(r=>r.map(x=>x==null?'':String(x)))}};
Sheet.prototype.getRange=function(r,c){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>s.rows[r-1+i][c-1+j]=x)});return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={};const ss={getId:()=>'SS1',getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n,[]))};let logs=[];
const CASES=[{id:'B-1',ptName:'أ',status:'شغّال',serviceType:'companion',startDate:'2026-12-01',endDate:'2026-12-31',staffId:'s1',ptDiagnosis:'سري',reqPhone:'0790000000'},
 {id:'B-2',ptName:'ب',status:'شغّال',serviceType:'nurse',startDate:'2026-12-01',endDate:'',staffId:'s2'},
 {id:'B-3',ptName:'ج',status:'منتهي',serviceType:'companion',startDate:'2026-11-01',endDate:'2026-11-30'},
 {id:'B-4',ptName:'د',status:'شغّال',serviceType:'visit',startDate:'2026-12-28'},
 {id:'B-5',ptName:'ه',status:'شغّال',serviceType:'companion',startDate:'2027-01-05'},
 {id:'B-6',ptName:'و',status:'مؤكد',serviceType:'companion',startDate:'2026-12-20',endDate:'2026-12-27'}];
const REPS=[{'رقم الحالة':'B-1','تاريخ التقرير':'28/12/2026','Timestamp':'28/12/2026 09:00:00'},{'رقم الحالة':'B-2','تاريخ التقرير':'','Timestamp':'27/12/2026 20:00:00'}];
let files=[],trig=[],t0=1000;
const mkFile=(name)=>{const f={name,at:t0++,trashed:false,getDateCreated:()=>new Date(f.at*1e9),setTrashed(x){f.trashed=x}};return f};
const folder={getFiles(){const l=files.filter(f=>!f.trashed);let i=0;return{hasNext:()=>i<l.length,next:()=>l[i++]}}};
const ctx={console,Date,JSON,Math,String,Number,Object,Error,LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 ss_:()=>ss,now_:()=>'2026-12-28 12:00',today_:()=>'2026-12-28',log_:(...a)=>logs.push(a),settings_:()=>({nurseSheet:'NF'}),
 formRows_:r=>r==='NF'?REPS:[],readAll_:n=>n==='Cases'?CASES:[],
 parseFormDate_:s=>{const m=String(s||'').match(/(\d{1,2})\/(\d{1,2})\/(\d{4})/);return m?m[3]+'-'+('0'+m[2]).slice(-2)+'-'+('0'+m[1]).slice(-2):''},
 auth_:t=>{if(t!=='office')throw new Error('AUTH');return{username:'yaseen'}},appendText_:(sh,v)=>sh.rows.push(v.map(String)),
 Utilities:{formatDate:(d,z,f)=>'2026-12-28 03:00'},
 DriveApp:{getFoldersByName:()=>({hasNext:()=>true,next:()=>folder}),createFolder:()=>folder,getFileById:id=>({makeCopy:(n,fo)=>{if(id!=='SS1')throw 1;files.push(mkFile(n))}})},
 ScriptApp:{getProjectTriggers:()=>trig,deleteTrigger:t=>{trig=trig.filter(x=>x!==t);ctx.ScriptApp._t=trig},WeekDay:{FRIDAY:'FRI'},
  newTrigger:h=>{const b={timeBased:()=>b,onWeekDay:()=>b,atHour:()=>b,inTimezone:()=>b,create:()=>{const t={getHandlerFunction:()=>h};trig.push(t);return t}};return b}}};
ctx.ScriptApp.getProjectTriggers=()=>trig;
vm.createContext(ctx);vm.runInContext(fs.readFileSync(__dirname+'/Office.gs','utf8'),ctx);
let ok=true;const t=(n,c,x)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n,x===undefined?'':JSON.stringify(x))};
const A=(a,p,tk)=>ctx.officeAdmin(tk||'office',a,p);
t('بدون جلسة مرفوض',A('missing',{},'bad').auth);
const M=A('missing');t('missing ok',M.ok,M.error);const ids=M.data.cases.map(c=>c.id);
t('B-2 بس (B-1 إجا تقريره، المنتهية والزيارة واللي ما بلّشت واللي خلصت مش محسوبين)',ids.join()==='B-2',ids);
t('ما بيرجّع تشخيص ولا رقم الأهل',!/سري|0790000000/.test(JSON.stringify(M.data)));
t('sentList فاضي',A('sentList',{caseId:'B-1'}).data.length===0);
t('sentSet',A('sentSet',{caseId:'B-1',key:'5'}).ok);t('sentSet مرتين ما بيكرر',A('sentSet',{caseId:'B-1',key:'5'}).ok&&sheets.SentMarks.rows.length===2);
t('sentSet بالتاريخ',A('sentSet',{caseId:'B-1',key:'2026-12-28'}).ok);
t('sentList',JSON.stringify(A('sentList',{caseId:'B-1'}).data)==='["5","2026-12-28"]');
t('حالة ثانية لحالها',A('sentList',{caseId:'B-2'}).data.length===0);
t('مفتاح غريب مرفوض',!A('sentSet',{caseId:'B-1',key:'=HACK()'}).ok);
t('حالة مش موجودة مرفوضة',!A('sentSet',{caseId:'B-99',key:'1'}).ok);
t('الورقة فيها الرقم والمفتاح بس',sheets.SentMarks.rows[1].slice(0,2).join()==='B-1,5');
let I=A('backupInfo').data;t('قبل الإعداد: مش شغّالة',!I.on&&I.count===0,I);
ctx.backupSetup();I=A('backupInfo').data;t('بعد backupSetup: شغّالة ونسخة وحدة',I.on&&I.count===1,I);
ctx.backupSetup();t('إعداد مرتين: تريغر واحد',trig.length===1);
for(let i=0;i<9;i++)ctx.backupWeekly();I=A('backupInfo').data;t('بيضل آخر 8 بس',I.count===8,I);
t('backupNow',A('backupNow').ok&&files.length===12);
t('أمر غريب مرفوض',!A('wipe').ok);
console.log(ok?'النتيجة: كله نجح':'في فشل');process.exit(ok?0:1);
