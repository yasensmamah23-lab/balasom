// فحص Expenses.gs ببيانات وهمية: node apps-script/harness_exp.js
const fs=require('fs'),vm=require('vm');
function Sheet(name,rows){this.name=name;this.rows=rows||[]}
Sheet.prototype.getDataRange=function(){const s=this;return{getDisplayValues:()=>s.rows.map(r=>r.map(x=>x==null?'':String(x)))}};
Sheet.prototype.getRange=function(r,c){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>s.rows[r-1+i][c-1+j]=x)});return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={};const ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n,[]))};let logs=[];
const ctx={console,Date,JSON,Math,String,Number,Object,Error,LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 ss_:()=>ss,now_:()=>'2026-12-27 12:00',log_:(...a)=>logs.push(a),auth_:t=>{if(t!=='office')throw new Error('AUTH');return{username:'yaseen'}},
 appendText_:(sh,v)=>sh.rows.push(v.map(String))};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(__dirname+'/Expenses.gs','utf8'),ctx);
let ok=true;const t=(n,c,x)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n,x===undefined?'':JSON.stringify(x))};
const A=(a,p,tk)=>ctx.expAdmin(tk||'office',a,p);
t('بدون جلسة مرفوض',A('list',{month:'2026-12'},'bad').auth);
t('شهر فاضي',A('list',{month:'2026-12'}).data.total===0);
t('ورقة Expenses انعملت بالعناوين',sheets.Expenses&&sheets.Expenses.rows[0].join()==='id,date,category,amount,note,by,createdAt,deleted');
const a1=A('add',{date:'2026-12-20',category:'دعاية وإعلان',amount:'50',note:'إعلان فيسبوك'});t('إضافة',a1.ok,a1);
t('إضافة ثانية',A('add',{date:'2026-12-25',category:'نقل ومواصلات',amount:12.5}).ok);
t('شهر ثاني',A('add',{date:'2026-11-30',category:'غيره',amount:7}).ok);
let L=A('list',{month:'2026-12'}).data;t('مجموع الشهر 62.5',L.total===62.5,L.total);t('الأحدث أول',L.items[0].date==='2026-12-25');
t('الشهر الثاني لحاله',A('list',{month:'2026-11'}).data.total===7);
t('مبلغ صفر مرفوض',!A('add',{date:'2026-12-20',category:'x',amount:0}).ok);
t('مبلغ سالب مرفوض',!A('add',{date:'2026-12-20',category:'x',amount:-5}).ok);
t('بدون نوع مرفوض',!A('add',{date:'2026-12-20',category:' ',amount:5}).ok);
t('تاريخ غلط مرفوض',!A('add',{date:'20/12',category:'x',amount:5}).ok);
t('نص طويل بينقص',A('add',{date:'2026-12-01',category:'x'.repeat(99),amount:1}).ok&&sheets.Expenses.rows.at(-1)[2].length===40);
t('حذف',A('del',{id:a1.data.id}).ok);
L=A('list',{month:'2026-12'}).data;t('بعد الحذف 13.5',L.total===13.5,L.total);
t('السطر ضل بالشيت معلّم',sheets.Expenses.rows.some(r=>r[0]===a1.data.id&&r[7]==='نعم'));
t('حذفه مرتين مرفوض',!A('del',{id:a1.data.id}).ok);
t('id غريب مرفوض',!A('del',{id:'x;1'}).ok);
t('أمر غريب مرفوض',!A('wipe',{}).ok);
t('انكتب بالسجل',logs.length===5,logs.length);
console.log(ok?'النتيجة: كله نجح':'في فشل');process.exit(ok?0:1);
