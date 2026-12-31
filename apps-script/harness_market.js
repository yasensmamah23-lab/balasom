// فحص Market.gs ببيانات وهمية: node apps-script/harness_market.js
const fs=require('fs'),vm=require('vm');
function Sheet(name,rows){this.name=name;this.rows=rows||[]}
Sheet.prototype.getDataRange=function(){const s=this;return{getDisplayValues:()=>s.rows.map(r=>r.map(String))}};
Sheet.prototype.getRange=function(r,c){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>s.rows[r-1+i][c-1+j]=x)});return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={};const ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n,[]))};
const cache={};let logs=[],uu=0;
const STAFF=[{id:'s1',name:'سامر مثال وهمي',type:'مرافق',area:'عمان - طبربور',phone:'0791111111',active:'نعم',rating:'4.5',specialty:'كبار سن'},
 {id:'s2',name:'رنا مثال',type:'ممرضة',area:'الزرقاء - حي معصوم',phone:'0782222222',active:'نعم',rating:''},
 {id:'s3',name:'خالد مثال',type:'ممرض',area:'إربد',phone:'0773333333',active:'لا'},
 {id:'s4',name:'منى مثال',type:'مرافقة',area:'عمان',phone:'0794444444',active:'نعم'}];
const CASES=[{id:'B-1',status:'شغّال',staffId:'s1',endDate:'2027-01-10'},{id:'B-2',status:'منتهي',staffId:'s2',endDate:'2026-12-01'}];
const ctx={console,Date,JSON,Math,String,Number,Object,Error,
 LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 CacheService:{getScriptCache:()=>({get:k=>cache[k]||null,put:(k,v)=>{cache[k]=v},remove:k=>{delete cache[k]}})},
 Utilities:{getUuid:()=>String(++uu).padStart(8,'0')+'-abcd-ef12-3456-7890abcdef12',formatDate:(d,z,f)=>f==='yyyy-MM-dd'?'2026-12-30':'2612301200'},
 ss_:()=>ss,now_:()=>'2026-12-30 12:00',log_:(...a)=>logs.push(a),
 readAll_:n=>n==='Staff'?STAFF:n==='Cases'?CASES:[],
 auth_:t=>{if(t!=='office')throw new Error('AUTH');return{username:'yaseen'}},
 appendText_:(sh,v)=>sh.rows.push(v.map(String))};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(__dirname+'/Market.gs','utf8'),ctx);
let ok=true;const t=(n,c,x)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n,x===undefined?'':JSON.stringify(x))};
t('بدون تعليم ما حدا بيطلع',ctx.marketList().data.length===0);
t('المكتب بدون جلسة مرفوض',ctx.marketAdmin('bad','show',{staffId:'s1',on:1}).auth);
['s1','s2','s3'].forEach(id=>ctx.marketAdmin('office','show',{staffId:id,on:1}));
t('شخص مش بالطاقم مرفوض',!ctx.marketAdmin('office','show',{staffId:'zz',on:1}).ok);
const L=ctx.marketList().data;
t('بيطلع اللي انعلّموا والشغّالين معنا بس (s3 موقوف، s4 مش معلّم)',L.length===2,L.map(x=>x.first));
const pub=JSON.stringify(L);
t('ما في رقم ولا اسم كامل ولا id حقيقي',!/079|078|077|وهمي|"s1"|"s2"|طبربور|معصوم/.test(pub),pub);
t('الاسم الأول والمحافظة بس',L.some(x=>x.first==='رنا'&&x.gov==='الزرقاء'&&x.type==='ممرض'&&x.fem));
t('المشغول مش متاح ومعه لإيمتى، والمتاح أول',L[0].first==='رنا'&&L[0].free&&!L[1].free&&L[1].freeFrom==='2027-01-10');
t('التقييم',L[1].rating===4.5&&L[0].rating===null);
ctx.marketAdmin('office','show',{staffId:'s2',on:0});
t('الإخفاء بيشيله فوراً',ctx.marketList().data.length===1);
t('ورقة التعليم ما فيها أسماء ولا أرقام',!/مثال|079|078/.test(JSON.stringify(sheets.MarketShow.rows)));
const key=L[1].key;
t('طلب بدون اسم مرفوض',!ctx.marketRequest({phone:'0790000000',area:'عمان',service:'مرافق'}).ok);
t('رقم غلط مرفوض',!ctx.marketRequest({name:'أبو مثال',phone:'079123',area:'عمان',service:'مرافق'}).ok);
t('خدمة غريبة مرفوضة',!ctx.marketRequest({name:'أبو مثال',phone:'0790000000',area:'عمان',service:'x'}).ok);
const R=ctx.marketRequest({name:'أبو مثال',phone:'٠٧٩٠٠٠٠٠٠٠',area:'عمان - خلدا',service:'مرافق',shift:'12',startDate:'2027-01-02',key,note:'=HYPERLINK("x")<b>'});
t('طلب صح بينحفظ (والأرقام العربية بتنقبل)',R.ok,R);
const row=sheets.MarketRequests.rows[1];
t('الطلب فيه الممرض اللي اختاره (من المفتاح)',row[8]==='سامر (مرافق)'&&row[9]==='s1',row);
t('الرقم انحفظ أرقام إنجليزي، والملاحظة بدون < >',row[3]==='0790000000'&&!/[<>]/.test(row[10]));
t('فخ الروبوتات: ما بينحفظ',ctx.marketRequest({website:'x',name:'بوت',phone:'0790000001',area:'a',service:'مرافق'}).ok&&sheets.MarketRequests.rows.length===2);
t('مفتاح مخفي ما بيطلع اسمه',ctx.marketRequest({name:'أم مثال',phone:'0780000000',area:'الزرقاء',service:'ممرض',key:L[0].key}).ok&&sheets.MarketRequests.rows[2][8]==='');
ctx.marketRequest({name:'أبو مثال',phone:'0790000000',area:'عمان',service:'مرافق'});ctx.marketRequest({name:'أبو مثال',phone:'0790000000',area:'عمان',service:'مرافق'});
const n=sheets.MarketRequests.rows.length;ctx.marketRequest({name:'أبو مثال',phone:'0790000000',area:'عمان',service:'مرافق'});
t('نفس الرقم أكثر من 3 مرات ما بينحفظ',sheets.MarketRequests.rows.length===n);
const G=ctx.marketAdmin('office','get');
t('المكتب بيشوف الطلبات (الأحدث أول) ومين ظاهر',G.ok&&G.data.requests.length===n-1&&G.data.requests[0].status==='جديد'&&G.data.show.s1===true&&G.data.show.s2===false);
const id=G.data.requests[G.data.requests.length-1].id;
t('حوّله لحالة',ctx.marketAdmin('office','done',{id,caseId:'B-9'}).ok&&ctx.marketAdmin('office','get').data.requests.find(x=>x.id===id).status==='صار حالة');
t('أمر غريب مرفوض',!ctx.marketAdmin('office','delete',{}).ok);
t('كل إشي بالسجل',logs.length>=5);
// كبسات الواتساب والاتصال
const CK=()=>sheets.MarketClicks?sheets.MarketClicks.rows.slice(1):[];const CH={ref:'T-1234',via:'واتساب',service:'مرافق',gov:'عمان',sex:'f'};
t('كبسة: بتنحفظ بورقة لحالها',ctx.marketClick(Object.assign({key},CH)).ok&&CK().length===1&&CK()[0][2]==='T-1234'&&CK()[0][3]==='واتساب'&&CK()[0][5]==='عمان'&&CK()[0][6]==='ست',CK()[0]);
t('كبسة: الشخص المختار من المفتاح، وعمّان مش برّا',CK()[0][7]==='سامر (مرافق)'&&CK()[0][8]==='s1'&&CK()[0][9]==='');
t('كبسة: نفس الرقم مرتين بينحفظ مرة، والاتصال لحاله',ctx.marketClick(CH).ok&&CK().length===1&&ctx.marketClick(Object.assign({},CH,{via:'اتصال'})).ok&&CK().length===2);
t('كبسة: إربد بتنحفظ وعليها برّا التغطية',ctx.marketClick({ref:'T-2222',via:'اتصال',gov:'إربد'}).ok&&CK()[2][9]==='برّا التغطية');
t('كبسة: الزرقاء، وبدون محافظة، مش برّا',ctx.marketClick({ref:'T-3333',via:'واتساب',gov:'الزرقاء'}).ok&&ctx.marketClick({ref:'T-4444',via:'واتساب'}).ok&&CK()[3][9]===''&&CK()[4][9]==='');
let c0=CK().length;t('كبسة: فخ الروبوتات ما بيحفظ',ctx.marketClick({website:'x',ref:'T-5555',via:'واتساب'}).ok&&CK().length===c0);
t('كبسة: رقم طلب غلط أو نوع غريب مرفوض',!ctx.marketClick({ref:'=1+1',via:'واتساب'}).ok&&!ctx.marketClick({ref:'T-12345',via:'واتساب'}).ok&&!ctx.marketClick({ref:'T-5555',via:'فاكس'}).ok&&!ctx.marketClick().ok&&CK().length===c0);
ctx.marketClick({ref:'T-6666',via:'واتساب',service:'x'.repeat(9999),gov:'<b>0790000000'+'ص'.repeat(9999),sex:'أبو مثال',key:'0790000000',name:'أبو مثال',phone:'0790000000',note:'0790000000'});
t('كبسة: نص طويل أو غريب ما بينحفظ، بس الطلب ما بيضيع',CK().length===c0+1&&CK()[c0].join('').length<80,CK()[c0]);
t('كبسة: ولا اسم ولا رقم بينحفظ',!/مثال|079|078|077|[<>=]/.test(JSON.stringify(CK())));
t('كبسة: مفتاح شخص مخفي ما بيطلع اسمه',ctx.marketClick({ref:'T-7777',via:'واتساب',key:L[0].key}).ok&&CK()[c0+1][7]==='');
const G2=ctx.marketAdmin('office','get').data;
t('المكتب بيشوف الكبسات الجديدة، والأحدث أول',G2.clicks.length===CK().length&&G2.clicks[0].ref==='T-7777'&&G2.requests.length>0);
const cid=G2.clicks.find(x=>x.ref==='T-2222').id,nReq=JSON.stringify(sheets.MarketRequests.rows);
t('عدّاد الأسبوع: نفس رقم الطلب مرة وحدة',G2.week.out===1&&G2.week.zarqa===2&&G2.week.none===3&&G2.week.amman===1+G2.requests.filter(r=>/عمان/.test(r.area)).length,G2.week);
t('شيله: بينشال من القائمة والعدّاد، وطلبات النموذج ما بتتأثر',ctx.marketAdmin('office','drop',{id:cid}).ok&&!ctx.marketAdmin('office','get').data.clicks.some(x=>x.id===cid)&&ctx.marketAdmin('office','get').data.week.out===0&&JSON.stringify(sheets.MarketRequests.rows)===nReq);
const kid=G2.clicks.find(x=>x.ref==='T-3333').id;
t('حوّله لحالة: بينربط برقم الحالة وبيضل بالعدّاد',ctx.marketAdmin('office','done',{id:kid,caseId:'B-12'}).ok&&CK()[3][10]==='صار حالة'&&CK()[3][11]==='B-12'&&ctx.marketAdmin('office','get').data.week.zarqa===2);
CK()[0][1]='2026-12-23 23:59';CK()[1][1]='2026-12-23 23:59';t('عدّاد الأسبوع: أقدم من 7 أيام ما بينحسب',ctx.marketAdmin('office','get').data.week.amman===G2.week.amman-1);
t('بدون جلسة ما حدا بيشوف الكبسات',ctx.marketAdmin('bad','get').auth&&!ctx.marketAdmin('bad','get').data);
for(let i=0;i<80;i++)ctx.marketClick({ref:'T-'+(8000+i),via:'واتساب'});
t('كبسة: حد بالساعة 60',CK().length===60&&!ctx.marketClick({ref:'T-9999',via:'واتساب'}).ok,CK().length);
console.log(ok?'النتيجة: كله نجح':'في فشل');process.exit(ok?0:1);
