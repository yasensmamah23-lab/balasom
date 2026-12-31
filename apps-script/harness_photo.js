// فحص Photo.gs مع Market.gs ببيانات وهمية: node apps-script/harness_photo.js
const fs=require('fs'),vm=require('vm');
function Sheet(name){this.name=name;this.rows=[]}
Sheet.prototype.getDataRange=function(){return{getDisplayValues:()=>this.rows.map(r=>r.map(String))}};
Sheet.prototype.getRange=function(r,c){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>{if(String(x).length>50000)throw new Error('cell');s.rows[r-1+i][c-1+j]=x})});return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={},ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n))},cache={},logs=[];let uu=0;
const STAFF=[{id:'s1',name:'سامر مثال',type:'مرافق',area:'عمان',active:'نعم'},{id:'s2',name:'رنا مثال',type:'ممرضة',area:'الزرقاء',active:'نعم'},{id:'s3',name:'هبة مثال',type:'مرافقة',area:'عمان',active:'نعم'}];
const ctx={console,Date,JSON,Math,String,Number,Object,Error,
 LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 CacheService:{getScriptCache:()=>({get:k=>cache[k]||null,getAll:ks=>{const o={};ks.forEach(k=>{if(cache[k])o[k]=cache[k]});return o},put:(k,v)=>{if(v.length>100000)throw new Error('cache');cache[k]=v},remove:k=>{delete cache[k]}})},
 Utilities:{getUuid:()=>String(++uu).padStart(8,'a')+'-abcd-ef12-3456-7890abcdef12',formatDate:()=>'2026-12-31'},
 ss_:()=>ss,now_:()=>'2026-12-31 12:00',today_:()=>'2026-12-31',log_:(...a)=>logs.push(a),
 readAll_:n=>n==='Staff'?STAFF:[],auth_:t=>{if(t!=='office')throw new Error('AUTH');return{username:'yaseen'}},
 tqAuth_:t=>{if(!/^tq-/.test(t||''))throw new Error('AUTH');return{s:{s:t.slice(3)}}},tqAuthFail_:()=>({ok:false,auth:true}),
 appendText_:(sh,v)=>{if(v.some(x=>String(x).length>50000))throw new Error('cell');sh.rows.push(v.map(String))}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(__dirname+'/Market.gs','utf8')+'\n'+fs.readFileSync(__dirname+'/Photo.gs','utf8'),ctx);
let ok=true;const t=(n,c,x)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n,x===undefined?'':JSON.stringify(x))};
const P=c=>'data:image/jpeg;base64,/9j/'+c.repeat(39000),pub=()=>ctx.marketPhotos().data,set=(id,img)=>ctx.staffPhoto('tq-'+id,'set',{img,agree:true}),adm=(a,p)=>ctx.photoAdmin('office',a,p);
['s1','s2','s3'].forEach(id=>ctx.marketAdmin('office','show',{staffId:id,on:1}));
t('بدون صور: قائمة فاضية',ctx.marketPhotos().ok&&!Object.keys(pub()).length);
t('بدون دخول مرفوض (طاقم ومكتب)',ctx.staffPhoto('x','set',{}).auth&&ctx.photoAdmin('x','ok',{staffId:'s1'}).auth);
t('بدون موافقة مرفوض',!ctx.staffPhoto('tq-s1','set',{img:P('A')}).ok);
t('مش صورة JPEG مرفوض',!set('s1','data:image/svg+xml;base64,'+'A'.repeat(300)).ok&&!set('s1',P('A')+'"><script>').ok&&!set('s1',{}).ok);
t('كبيرة كثير مرفوض',!set('s1',P('AA')).ok);
t('صورة صح بتنحفظ وبتستنى المكتب',set('s1',P('A')).ok&&adm('list').data.map(x=>x.id).join()==='s1');
t('قبل موافقة المكتب ما بتطلع للأهل',!Object.keys(pub()).length);
t('المكتب ما بيقدر يوافق على صورة ما شافها',!adm('ok',{staffId:'s1',img:P('B')}).ok);
t('بعد الموافقة بتطلع فوراً وبمفتاح عشوائي',adm('ok',{staffId:'s1',img:P('A')}).ok&&Object.keys(pub()).length===1&&!pub().s1&&/^[a-f0-9]{16}$/.test(Object.keys(pub())[0]));
['s2','s3'].forEach(id=>{set(id,P('C'));adm('ok',{staffId:id,img:P('C')})});
t('3 صور كبار: بيطلعوا كلهم، ومن الكاش كمان',Object.keys(pub()).length===3&&Object.keys(pub()).length===3&&!!cache.PH_LIST);
set('s1',P('D'));t('صورة جديدة: القديمة بتضل لحد الموافقة',JSON.stringify(pub()).includes('AAAA')&&!JSON.stringify(pub()).includes('DDDD'));
t('رفض الجديدة بيخلّي القديمة',adm('no',{staffId:'s1'}).ok&&JSON.stringify(pub()).includes('AAAA')&&!adm('list').data.length);
delete cache.PH_LIST;STAFF[0].active='لا';t('مش شغّال معنا: صورته بتختفي',Object.keys(pub()).length===2);STAFF[0].active='نعم';
delete cache.PH_LIST;ctx.marketAdmin('office','show',{staffId:'s1',on:0});t('مخفي من الصفحة: صورته بتختفي',Object.keys(pub()).length===2);
t('بيشيلها بنفسه وبتنمسح من الورقة',ctx.staffPhoto('tq-s1','del').ok&&!JSON.stringify(sheets.StaffPhotos.rows).includes('AAAA'));
t('المكتب بيشيل',adm('del',{staffId:'s2'}).ok&&Object.keys(pub()).length===1);
let c=0;for(let i=0;i<14;i++)if(set('s2',P('E')).ok)c++;t('حد 10 باليوم',c===9||c===10,c);
t('أمر غريب مرفوض',!ctx.staffPhoto('tq-s1','ok',{}).ok&&!adm('set',{staffId:'s1'}).ok);
t('السجل ما فيه صور',logs.length>5&&!JSON.stringify(logs).includes('base64'));
console.log(ok?'النتيجة: كله نجح':'في فشل');process.exit(ok?0:1);
