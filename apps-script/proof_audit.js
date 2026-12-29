const fs=require('fs'),vm=require('vm');let h=fs.readFileSync('harness_staff.js','utf8');h=h.slice(0,h.indexOf("const H = ["));eval(h.replace(/const dir = __dirname;/,"const dir='.';").replace(/const (sheets|props|cache|ctx) /g,'var $1 ')+`
;const H=['id','status','ptName','ptDiagnosis','ptMeds','serviceType','shift','startDate','endDate','total','staffId','staffPay','contractStatus'];
sheets['Cases']=new Sheet('Cases',[H,['B1006','شغّال','مريض قديم','سكري','أنسولين','companion','24','2026-12-01','2026-12-30','500','s1','300','موقّع']]);
for(const n of['Installments','Payments','Leaves'])sheets[n]=new Sheet(n,[['id','caseId','dueDate','amount','date','familyCharge','subPay']]);
sheets['Staff']=new Sheet('Staff',[['id','name','phone','type','active'],['s1','م','0791111111','مرافق','نعم']]);
sheets['تقارير الممرضين']=new Sheet('x',[['Timestamp','رقم الحالة','تاريخ التقرير','التقييم العام','ملاحظات'],['','B1006','19/12/2026','مستقر','تقرير ما راجعه المكتب']]);
const R=x=>JSON.parse(vm.runInContext('JSON.stringify('+x+')',ctx));
R("famAdmin('office','set',{caseId:'B1006',nid:'9000000001',pw:'secret1'})");
let t=R("familyLogin('9000000001','secret1')").token;
console.log('أ) الأهل بيشوفوا التقرير قبل أي مراجعة؟',R("familyGet('"+t+"')").data.reports.length>0?'نعم':'لا');
R("staffAdmin('office','noteSet',{caseId:'B1006',note:'ملاحظة المريض القديم'})");
// حذف الحالة زي deleteCase (ما بيلمس FamilyAccess ولا StaffNotes ولا التقارير)، وحالة جديدة بنفس معادلة saveCase
sheets['Cases'].rows=[H,['B1005','شغّال','غيره','','','companion','8','','','1','','','']];
const all=R("readAll_('Cases')");const n=all.reduce((m,x)=>Math.max(m,parseFloat(String(x.id).replace(/\\D/g,''))||0),1000)+1;
sheets['Cases'].rows.push(['B'+n,'شغّال','مريض جديد غيره','سرطان','مورفين','companion','24','2026-12-20','2027-01-20','700','s1','300','مش موقّع']);
console.log('ب) رقم الحالة الجديدة بعد الحذف: B'+n);
let l=R("familyLogin('9000000001','secret1')");console.log('   أهل المريض القديم بيدخلوا؟',l.ok); if(l.ok){const d=R("familyGet('"+l.token+"')").data;console.log('   شو بيشوفوا:',d.pt.name,'|',d.pt.diagnosis,'|',d.pt.meds,'| تقارير القديم:',d.reports.length)}
console.log('   والجلسة القديمة لسا شغّالة؟',R("familyGet('"+t+"')").ok,'| ملاحظة المرافق القديمة:',R("staffAdmin('office','noteGet',{caseId:'B"+n+"'})").data);
// زيادة على الأهل بيوم إجازة مع جدول دفعات
sheets['Installments'].rows.push(['i1','B1005','2026-12-01','100','','','']);
console.log('ج) زيادة 15 على الأهل مع جدول دفعات:',JSON.stringify(R("(()=>{const f=caseFinance_({total:'100',startDate:'2026-12-01'},[{id:'i',dueDate:'2026-12-01',amount:'100'}],[{amount:'100',date:'2026-12-02'}],[{familyCharge:'15',subPay:'10'}],[]);return {remaining:f.remaining,dueLater:f.schedule.filter(i=>i.left>0.001)}})()")));
// تغيير رقم الموظف بملفه: دخول الرقم القديم
R("staffAdmin('office','set',{staffId:'s1',phone:'0791111111',pin:'482913'})");let k=R("staffLogin('0791111111','482913')");
sheets['Staff'].rows[1][2]='0799999999';console.log('د) بعد تصليح رقم المرافق بملفه، الرقم القديم لسا بيدخل؟',R("staffGet('"+k.token+"')").ok,R("staffLogin('0791111111','482913')").ok);
`);
