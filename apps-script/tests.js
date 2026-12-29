const H=['id','status','ptName','ptAge','ptDiagnosis','reqPhone','staffId','staffPay','serviceType','shift','startDate','endDate','total','pkgLabel','notes'];
sheets['Cases']=new Sheet('Cases',[H,['B1001','شغّال','مريض أ','70','سكري','0790000000','s1','300','companion','12','2026-12-01','2026-12-30','500','','ملاحظة مكتب'],['B1002','شغّال','مريض ب','80','ضغط','0790000001','s1','300','nurse','24','2026-12-01','2026-12-30','900','',''],['B1003','ملغي','مريض ج','1','','0790000003','','','companion','8','','','100','','']]);
sheets['Staff']=new Sheet('Staff',[['id','name','phone','active'],['s1','سامر','0795555555','نعم']]);
sheets['Installments']=new Sheet('Installments',[['id','caseId','dueDate','amount','note'],['I1','B1001','2026-12-01','250',''],['I2','B1001','2026-12-15','250',''],['I3','B1002','2026-12-01','900','']]);
sheets['Payments']=new Sheet('Payments',[['id','caseId','date','amount','method'],['P1','B1001','2026-12-01','250','كاش'],['P2','B1002','2026-12-01','100','كليك']]);
sheets['Leaves']=new Sheet('Leaves',[['id','caseId','date','staffId','subStaffId','subPay','familyCharge','note'],['L1','B1001','2026-12-05','s1','s2','10','20','']]);
sheets['تقارير الممرضين']=new Sheet('x',[['Timestamp','رقم الحالة','اسم الممرض / المرافق','تاريخ التقرير','الضغط (مثال 120/80)','التقييم العام','الإقرار','التوقيع (اسمك الكامل)'],['19/12/2026 08:00:00','B1001','سامر','19/12/2026','120/80','مستقر','أقر','سامر الكامل'],['18/12/2026 08:00:00','B1002','سامر','18/12/2026','130/90','مستقر','أقر','x']]);
let ok=true;const t=(n,c)=>{ok=ok&&!!c;console.log((c?'✅ ':'❌ ')+n)};
// office set
t('بدون جلسة مكتب مرفوض',famAdmin('bad','set',{caseId:'B1001',nid:'9000000001',pw:'abc123'}).auth);
t('رقم وطني قصير مرفوض',!famAdmin('office','set',{caseId:'B1001',nid:'123',pw:'abc123'}).ok);
t('بدون كلمة سر أول مرة مرفوض',!famAdmin('office','set',{caseId:'B1001',nid:'9000000001'}).ok);
t('تعيين للحالة 1',famAdmin('office','set',{caseId:'B1001',nid:'٩٠٠٠٠٠٠٠٠١',pw:'abc123'}).ok);
t('تعيين للحالة 2',famAdmin('office','set',{caseId:'B1002',nid:'9000000002',pw:'zzz999'}).ok);
t('تعيين للملغية',famAdmin('office','set',{caseId:'B1003',nid:'9000000003',pw:'ccc111'}).ok);
const g=famAdmin('office','get',{caseId:'B1001'}).data;t('get بيرجّع الرقم بدون كلمة السر',g.nid==='9000000001'&&g.hasPw&&!('hash' in g)&&!('salt' in g));
t('كلمة السر مش محفوظة نص',!JSON.stringify(sheets.FamilyAccess.rows).includes('abc123'));
// login
t('كلمة سر غلط',!familyLogin('9000000001','wrong').ok);
t('كلمة سر حالة ثانية ما بتفتح هاي',!familyLogin('9000000001','zzz999').ok);
t('الحالة الملغية ما بتفوت',!familyLogin('9000000003','ccc111').ok);
const L=familyLogin('9000000001','abc123');t('دخول صح',L.ok&&L.token);
const d=familyGet(L.token);t('familyGet ok',d.ok);
const s=JSON.stringify(d.data);
t('بس حالته',d.data.pt.name==='مريض أ'&&!s.includes('مريض ب'));
t('ما في أجرة طاقم ولا ربح ولا ملاحظات مكتب ولا أرقام ولا اسم الممرض',!/staffPay|profit|staffOwed|ملاحظة مكتب|0790000000|سامر|subPay/.test(s));
t('الحسابات: السعر 520 (مع الإجازة) دفع 250 ضايل 270',d.data.fin.total===520&&d.data.fin.paid===250&&d.data.fin.remaining===270);
t('الدفعات الجاية',JSON.stringify(d.data.fin.due)==='[{"date":"2026-12-15","amount":250}]');
t('التقارير بس تبعته وبدون الإقرار والتوقيع',d.data.reports.length===1&&d.data.reports[0].date==='2026-12-19'&&JSON.stringify(d.data.reports[0].items)==='[["الضغط (مثال 120/80)","120/80"],["التقييم العام","مستقر"]]');
// change pw kills session
famAdmin('office','set',{caseId:'B1001',nid:'9000000001',pw:'new456'});
t('تغيير كلمة السر بيطلّع الأهل',familyGet(L.token).auth);
const L2=familyLogin('9000000001','new456');t('كلمة السر الجديدة بتشتغل',L2.ok);
t('تعديل الرقم بدون كلمة سر بيضل',famAdmin('office','set',{caseId:'B1001',nid:'9000000001'}).ok&&familyGet(L2.token).ok);
famAdmin('office','off',{caseId:'B1001'});t('وقف الدخول بيطلّعهم',familyGet(L2.token).auth&&!familyLogin('9000000001','new456').ok);
famAdmin('office','set',{caseId:'B1001',nid:'9000000001'});
// lockout
for(const k in cache)delete cache[k];
for(let i=0;i<5;i++)familyLogin('9000000002','bad');
t('بعد 5 غلط بيوقف حتى لو صح',/محاولات/.test(familyLogin('9000000002','zzz999').error));
for(const k in cache)delete cache[k];
t('بعد ربع ساعة بيرجع',familyLogin('9000000002','zzz999').ok);
const L3=familyLogin('9000000001','new456');familyLogout(L3.token);t('خروج',familyGet(L3.token).auth);
t('جلسة منتهية',(()=>{const x=familyLogin('9000000001','new456');const k='F_'+x.token;const o=JSON.parse(props[k]);o.exp=1;props[k]=JSON.stringify(o);return familyGet(x.token).auth&&!(k in props)})());
console.log(ok?'النتيجة: كله نجح':'في فشل');
