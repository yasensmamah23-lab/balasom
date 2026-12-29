const crypto=require('crypto'),fs=require('fs'),vm=require('vm');
function Sheet(name,rows){this.name=name;this.rows=rows||[]}
Sheet.prototype.getDataRange=function(){const s=this;return{getDisplayValues:()=>s.rows.map(r=>r.map(String))}};
Sheet.prototype.getRange=function(r,c,nr,nc){const s=this;const o={setValues(v){v.forEach((row,i)=>{s.rows[r-1+i]=s.rows[r-1+i]||[];row.forEach((x,j)=>s.rows[r-1+i][c-1+j]=x)});return o},setValue(x){s.rows[r-1][c-1]=x;return o},setNumberFormat(){return o},setFontWeight(){return o}};return o};
Sheet.prototype.getLastRow=function(){return this.rows.length};Sheet.prototype.getMaxRows=()=>1000;Sheet.prototype.getMaxColumns=()=>26;Sheet.prototype.setFrozenRows=()=>{};
const sheets={};
const ss={getSheetByName:n=>sheets[n]||null,insertSheet:n=>(sheets[n]=new Sheet(n,[]))};
const props={},cache={};let uuid=0;
const ctx={console,Date,JSON,Math,String,Number,Object,Error,
 Utilities:{sleep(){},getUuid:()=>'uuid-'+(++uuid)+'-xxxxxxxxxxxxxxxx',base64Encode:b=>Buffer.from(b).toString('base64'),
  computeDigest:(a,s)=>crypto.createHash('sha256').update(s,'utf8').digest(),DigestAlgorithm:{SHA_256:1},Charset:{UTF_8:1}},
 CacheService:{getScriptCache:()=>({get:k=>k in cache?cache[k]:null,put:(k,v)=>cache[k]=v,remove:k=>delete cache[k]})},
 PropertiesService:{getScriptProperties:()=>({getProperty:k=>k in props?props[k]:null,setProperty:(k,v)=>props[k]=v,deleteProperty:k=>delete props[k],getProperties:()=>Object.assign({},props)})},
 LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 ss_:()=>ss,props_:()=>ctx.PropertiesService.getScriptProperties(),sh_:n=>sheets[n],
 now_:()=>'2026-12-20 12:00',today_:()=>'2026-12-20',num_:v=>{const n=parseFloat(v);return isNaN(n)?0:n},
 log_:()=>{},settings_:()=>({nurseSheet:'تقارير الممرضين'}),
};
ctx.global=ctx;ctx.sheets=sheets;ctx.Sheet=Sheet;ctx.props=props;ctx.cache=cache;vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname+'/excerpt.js','utf8')+'\n'+fs.readFileSync(__dirname+'/Family.gs','utf8')+'\n'+fs.readFileSync(__dirname+'/Staff.gs','utf8')+'\n'+fs.readFileSync(__dirname+'/Invite.gs','utf8')+'\n'+fs.readFileSync(__dirname+'/Guard.gs','utf8')+'\n'+fs.readFileSync(__dirname+'/tests.js','utf8'),ctx);
