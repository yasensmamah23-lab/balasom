// فحص صفحة الطاقم ببيانات وهمية: node apps-script/harness_staff.js
const crypto = require('crypto'), fs = require('fs'), vm = require('vm');
function Sheet(name, rows) { this.name = name; this.rows = rows || [] }
Sheet.prototype.getDataRange = function () { const s = this; return { getDisplayValues: () => s.rows.map(r => r.map(x => String(x == null ? '' : x))) } };
Sheet.prototype.getRange = function (r, c, nr, nc) { const s = this; const o = { setValues(v) { v.forEach((row, i) => { s.rows[r - 1 + i] = s.rows[r - 1 + i] || []; row.forEach((x, j) => s.rows[r - 1 + i][c - 1 + j] = x) }); return o }, setValue(x) { s.rows[r - 1][c - 1] = x; return o }, setNumberFormat() { return o }, setFontWeight() { return o } }; return o };
Sheet.prototype.getLastRow = function () { return this.rows.length }; Sheet.prototype.getMaxRows = () => 1000; Sheet.prototype.getMaxColumns = () => 26; Sheet.prototype.setFrozenRows = () => { };
const sheets = {};
const ss = { getSheetByName: n => sheets[n] || null, insertSheet: n => (sheets[n] = new Sheet(n, [])) };
const props = {}, cache = {}; let uuid = 0;
const ctx = {
  console, Date, JSON, Math, String, Number, Object, Error,
  Utilities: {
    sleep() { }, getUuid: () => 'uuid-' + (++uuid) + '-xxxxxxxxxxxxxxxx', base64Encode: b => Buffer.from(b).toString('base64'),
    computeDigest: (a, s) => crypto.createHash('sha256').update(s, 'utf8').digest(), DigestAlgorithm: { SHA_256: 1 }, Charset: { UTF_8: 1 },
    formatDate: () => '20/12/2026 09:30:00'
  },
  CacheService: { getScriptCache: () => ({ get: k => k in cache ? cache[k] : null, put: (k, v) => cache[k] = v, remove: k => delete cache[k] }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => k in props ? props[k] : null, setProperty: (k, v) => props[k] = v, deleteProperty: k => delete props[k], getProperties: () => Object.assign({}, props) }) },
  LockService: { getScriptLock: () => ({ waitLock() { }, releaseLock() { } }) },
  ss_: () => ss, props_: () => ctx.PropertiesService.getScriptProperties(), sh_: n => sheets[n],
  now_: () => '2026-12-20 12:00', today_: () => '2026-12-20', num_: v => { const n = parseFloat(v); return isNaN(n) ? 0 : n },
  log_: () => { }, settings_: () => ({ nurseSheet: 'تقارير الممرضين' }),
};
ctx.global = ctx; vm.createContext(ctx);
const dir = __dirname;
vm.runInContext(fs.readFileSync(dir + '/excerpt.js', 'utf8') + '\n' + fs.readFileSync(dir + '/Family.gs', 'utf8') + '\n' + fs.readFileSync(dir + '/Staff.gs', 'utf8') + '\n' + fs.readFileSync(dir + '/Invite.gs', 'utf8') + '\n' + fs.readFileSync(dir + '/Guard.gs', 'utf8'), ctx);

const H = ['id', 'status', 'ptName', 'ptGender', 'ptAge', 'ptDiagnosis', 'ptChronic', 'ptMeds', 'ptAllergy', 'ptMobility', 'ptDevices', 'ptArea', 'ptAddress', 'ptLocation', 'homeNotes', 'reqName', 'reqPhone', 'reqPhone2', 'staffId', 'staffPay', 'serviceType', 'shift', 'startDate', 'endDate', 'total', 'pkgLabel', 'notes'];
sheets['Cases'] = new Sheet('Cases', [H,
  ['B1001', 'شغّال', 'مريض أ', 'ذكر', '70', 'سكري', 'ضغط', 'انسولين', 'بنسلين', 'بمساعدة', '', 'خلدا', 'شارع 1', 'https://maps.example/a', 'الطابق 2', 'ابن المريض', '0791111111', '0792222222', 's1', '300', 'companion', '12', '2026-12-01', '2026-12-30', '500', '', 'ملاحظة مكتب سرية'],
  ['B1002', 'شغّال', 'مريض ب', 'أنثى', '80', 'جلطة', '', '', '', '', '', 'عبدون', '', '', '', 'بنت', '0793333333', '', 's2', '320', 'nurse', '24', '2026-12-01', '2026-12-30', '900', '', ''],
  ['B1003', 'ملغي', 'مريض ج', '', '1', '', '', '', '', '', '', '', '', '', '', '', '', '', 's1', '', 'companion', '8', '', '', '100', '', ''],
  ['B1004', 'منتهي', 'مريض د', '', '1', '', '', '', '', '', '', '', '', '', '', '', '', '', 's1', '', 'companion', '8', '', '', '100', '', ''],
]);
sheets['Staff'] = new Sheet('Staff', [['id', 'name', 'phone', 'type', 'area', 'active', 'notes'],
  ['s1', 'سامر', '+962 79 000 0001', 'مرافق', 'خلدا', 'نعم', 'ملاحظة عن سامر'],
  ['s2', 'ليلى', '0790000002', 'ممرض', 'عبدون', 'نعم', ''],
  ['s3', 'قديم', '0790000003', 'مرافق', '', 'لا', '']]);
sheets['تقارير الممرضين'] = new Sheet('x', [['Timestamp', 'رقم الحالة', 'اسم الممرض / المرافق', 'تاريخ التقرير', 'الضغط (مثال 120/80)', 'التقييم العام', 'ملاحظات', 'الإقرار', 'التوقيع (اسمك الكامل)'],
  ['19/12/2026 08:00:00', 'B1001', 'سامر', '19/12/2026', '120/80', 'مستقر', '', 'أقر', 'سامر'],
  ['18/12/2026 08:00:00', 'B1002', 'ليلى', '18/12/2026', '130/90', 'مستقر', '', 'أقر', 'ليلى']]);
sheets['Installments'] = new Sheet('Installments', [['id', 'caseId', 'dueDate', 'amount', 'note']]);
sheets['Payments'] = new Sheet('Payments', [['id', 'caseId', 'date', 'amount', 'method']]);
sheets['Leaves'] = new Sheet('Leaves', [['id', 'caseId', 'date', 'staffId', 'subStaffId', 'subPay', 'familyCharge', 'note']]);

let ok = true; const t = (n, c) => { ok = ok && !!c; console.log((c ? '✅ ' : '❌ ') + n) };
const R = ctx;
// من النظام
t('بدون جلسة مكتب مرفوض', R.staffAdmin('bad', 'set', { staffId: 's1', pin: '482913' }).auth);
t('شخص مش موجود مرفوض', !R.staffAdmin('office', 'set', { staffId: 'zz', pin: '482913' }).ok);
t('بدون رمز أول مرة مرفوض', !R.staffAdmin('office', 'set', { staffId: 's1' }).ok);
const set1 = R.staffAdmin('office', 'set', { staffId: 's1', pin: '482913' });
t('تفعيل سامر، والرقم +962 بيصير 07', set1.ok && set1.data.phone === '0790000001');
t('تفعيل ليلى', R.staffAdmin('office', 'set', { staffId: 's2', pin: '٧٣٩٢٥١' }).ok);
t('نفس الرقم لشخص ثاني مرفوض', !R.staffAdmin('office', 'set', { staffId: 's3', phone: '0790000001', pin: '111222' }).ok);
t('رقم غلط مرفوض', !R.staffAdmin('office', 'set', { staffId: 's3', phone: '12345', pin: '111222' }).ok);
R.staffAdmin('office', 'set', { staffId: 's3', pin: '555123' });
const g = R.staffAdmin('office', 'get', { staffId: 's1' }).data;
t('get بيرجّع الرقم بدون الرمز', g.phone === '0790000001' && g.hasPin && !('hash' in g) && !('salt' in g));
t('الرمز مش محفوظ نص', !JSON.stringify(sheets.StaffAccess.rows).includes('482913'));
t('ملاحظة للمرافق', R.staffAdmin('office', 'noteSet', { caseId: 'B1001', note: 'انتبه للسكر قبل الأكل' }).ok && R.staffAdmin('office', 'noteGet', { caseId: 'B1001' }).data === 'انتبه للسكر قبل الأكل');
t('ملاحظة لحالة مش موجودة مرفوضة', !R.staffAdmin('office', 'noteSet', { caseId: 'X9', note: 'x' }).ok);

// الدخول
t('رمز غلط', !R.staffLogin('0790000001', '000000').ok);
t('رمز ليلى ما بيفتح سامر', !R.staffLogin('0790000001', '739251').ok);
t('اللي مش شغّال معنا ما بيفوت', !R.staffLogin('0790000003', '555123').ok);
const L = R.staffLogin('٠٧٩ ٠٠٠ ٠٠٠١', '٤٨٢٩١٣'); t('دخول بأرقام عربية ومسافات', L.ok && L.token);
const d = R.staffGet(L.token); t('staffGet ok', d.ok);
const s = JSON.stringify(d.data);
t('بس حالاته الشغّالة (مش الملغية ولا المنتهية ولا حالة ليلى)', d.data.cases.length === 1 && d.data.cases[0].id === 'B1001' && !s.includes('مريض ب') && !s.includes('مريض ج') && !s.includes('مريض د'));
t('ما في سعر ولا أجرة ولا رقم الأهل ولا ملاحظات المكتب ولا ملاحظات الطاقم', !/staffPay|total|500|300|0791111111|0792222222|ابن المريض|ملاحظة مكتب|ملاحظة عن سامر|reqPhone|pkg/.test(s));
t('معلومات المريض والعنوان والملاحظة ورقم الإدارة', d.data.cases[0].allergy === 'بنسلين' && d.data.cases[0].location === 'https://maps.example/a' && d.data.cases[0].note === 'انتبه للسكر قبل الأكل' && d.data.office === '0789188998' && d.data.cases[0].shift === 'شفت 12 ساعات');
t('تقاريره القديمة بس، بدون الإقرار والتوقيع', d.data.cases[0].reports.length === 1 && d.data.cases[0].reports[0].date === '2026-12-19' && !/أقر/.test(JSON.stringify(d.data.cases[0].reports)));

// التقرير
t('تقرير بدون إقرار مرفوض', !R.staffReport(L.token, 'B1001', { 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '120/80', 'ملاحظات': 'x' }).ok);
t('تقرير لحالة مش إله مرفوض', !R.staffReport(L.token, 'B1002', { agree: true, 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '1', 'ملاحظات': 'x' }).ok);
t('تقرير لحالة ملغية مرفوض', !R.staffReport(L.token, 'B1003', { agree: true, 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '1', 'ملاحظات': 'x' }).ok);
t('تقرير فاضي مرفوض', !R.staffReport(L.token, 'B1001', { agree: true, 'التقييم العام': 'مستقر' }).ok);
t('تاريخ بكرا مرفوض', !R.staffReport(L.token, 'B1001', { agree: true, date: '2026-12-21', 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '1', 'ملاحظات': 'x' }).ok);
const before = sheets['تقارير الممرضين'].rows.length;
const rr = R.staffReport(L.token, 'B1001', { agree: true, 'التقييم العام': 'أحسن من مبارح', 'الضغط (مثال 120/80)': '125/85', 'ملاحظات': 'أكل منيح', 'عمود غريب': 'x' });
const last = sheets['تقارير الممرضين'].rows[sheets['تقارير الممرضين'].rows.length - 1];
t('التقرير انحفظ سطر جديد بشيت الفورم', rr.ok && sheets['تقارير الممرضين'].rows.length === before + 1);
t('بأعمدة الفورم الصح', last[1] === 'B1001' && last[2] === 'سامر' && last[3] === '20/12/2026' && last[4] === '125/85' && last[5] === 'أحسن من مبارح' && last[6] === 'أكل منيح' && /^أقر أنا سامر/.test(last[7]) && last[8] === 'سامر' && last.length === 9);
const fam = (() => { R.famAdmin('office', 'set', { caseId: 'B1001', nid: '9000000001', pw: 'abc123' }); const x = R.familyLogin('9000000001', 'abc123'); return R.familyGet(x.token) })();
t('التقرير الجديد بيطلع للأهل', fam.ok && fam.data.reports[0].date === '2026-12-20' && JSON.stringify(fam.data.reports[0].items).includes('125/85'));
t('وبيطلع للمرافق بتقاريره', R.staffGet(L.token).data.cases[0].reports[0].date === '2026-12-20');

// تغيير الرمز
t('رمز قديم غلط', !R.staffChangePin(L.token, '111111', '864209').ok);
t('رمز سهل مرفوض', !R.staffChangePin(L.token, '482913', '123456').ok && !R.staffChangePin(L.token, '482913', '000000').ok);
const ch = R.staffChangePin(L.token, '482913', '864209');
t('تغيير الرمز بيعطي جلسة جديدة', ch.ok && ch.token && R.staffGet(ch.token).ok && R.staffGet(L.token).auth);
t('الرمز الجديد بيشتغل والقديم لأ', R.staffLogin('0790000001', '864209').ok && !R.staffLogin('0790000001', '482913').ok);

// المركز بيتحكّم
const L2 = R.staffLogin('0790000001', '864209');
R.staffAdmin('office', 'set', { staffId: 's1', pin: '246813' });
t('رمز جديد من المركز بيطلّعه', R.staffGet(L2.token).auth);
const L3 = R.staffLogin('0790000001', '246813');
R.staffAdmin('office', 'off', { staffId: 's1' });
t('وقف الدخول بيطلّعه وما بيقدر يدخل', R.staffGet(L3.token).auth && !R.staffLogin('0790000001', '246813').ok);
R.staffAdmin('office', 'set', { staffId: 's1' });
const L4 = R.staffLogin('0790000001', '246813'); t('رجّعنا الدخول بنفس الرمز', L4.ok);
sheets.Staff.rows[1][5] = 'لا';
t('إذا صار «مش شغّال معنا» بيطلع لحاله', R.staffGet(L4.token).auth);
sheets.Staff.rows[1][5] = 'نعم';
sheets.Cases.rows[1][18] = 's2';
const L5 = R.staffLogin('0790000001', '246813');
t('إذا الحالة انتقلت لحدا ثاني ما بيعود يشوفها', L5.ok && R.staffGet(L5.token).data.cases.length === 0);
sheets.Cases.rows[1][18] = 's1';

// التوقيف والخروج
for (const k in cache) delete cache[k];
for (let i = 0; i < 5; i++) R.staffLogin('0790000002', '000000');
t('بعد 5 غلط بيوقف حتى لو صح', /محاولات/.test(R.staffLogin('0790000002', '739251').error));
for (const k in cache) delete cache[k];
t('بعد ربع ساعة بيرجع', R.staffLogin('0790000002', '739251').ok);
const L6 = R.staffLogin('0790000002', '739251'); R.staffLogout(L6.token); t('خروج', R.staffGet(L6.token).auth);
t('جلسة منتهية', (() => { const x = R.staffLogin('0790000002', '739251'); const k = 'TQ_' + x.token; const o = JSON.parse(props[k]); o.exp = 1; props[k] = JSON.stringify(o); return R.staffGet(x.token).auth && !(k in props) })());
t('جلسات الأهل والطاقم ما بيختلطوا', (() => { const x = R.staffLogin('0790000002', '739251'); return R.familyGet(x.token).auth })());

// مراجعة الأمان 26/12
for (const k in cache) delete cache[k];
cache['TT_ALL'] = '999';
t('ضغط عام ما بيسكّر على الطاقم (بس بيبطّئ)', R.staffLogin('0790000002', '739251').ok);
for (const k in cache) delete cache[k];
for (let i = 0; i < 6; i++) R.staffLogin('0790000002', '739251');
t('أكثر إشي 3 جلسات لنفس الشخص', Object.keys(props).filter(k => k.indexOf('TQ_') === 0 && JSON.parse(props[k]).s === 's2').length === 3);
const Lr = R.staffLogin('0790000001', '246813');
t('تقرير أقدم من أسبوع مرفوض', /آخر أسبوع/.test(R.staffReport(Lr.token, 'B1001', { agree: true, date: '2026-12-01', 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '1', 'ملاحظات': 'x' }).error || ''));
R.staffReport(Lr.token, 'B1001', { agree: true, date: '2026-12-19', 'التقييم العام': 'مستقر', 'الضغط (مثال 120/80)': '1', 'ملاحظات': '=HYPERLINK("x")' });
const lr = sheets['تقارير الممرضين'].rows[sheets['تقارير الممرضين'].rows.length - 1];
t('نص بيبلّش بـ = بينحفظ كنص مش معادلة', lr[6].charCodeAt(0) === 0x200B && lr[6].slice(1) === '=HYPERLINK("x")');
for (let i = 0; i < 5; i++) R.staffChangePin(Lr.token, '000000', '864209');
t('تغيير الرمز: بعد 5 غلط بيوقف', /كثير/.test(R.staffChangePin(Lr.token, '246813', '864209').error || ''));

// وقف دخول الأهل لحاله بعد نهاية الحالة (قرار 26/12)، اليوم بالفحص 2026-12-20
for (const k in cache) delete cache[k];
const CS = sheets['Cases'], cs = (id) => CS.rows.find(r => r[0] === id), H2 = CS.rows[0];
const setC = (id, st, end) => { const r = cs(id); r[H2.indexOf('status')] = st; r[H2.indexOf('endDate')] = end };
setC('B1001', 'منتهي', '2026-12-10');
const fL = R.familyLogin('9000000001', 'abc123');
t('منتهية من 10 أيام: الأهل لسا بيدخلوا', fL.ok && R.familyGet(fL.token).ok);
t('النظام بيعرف لوين الدخول مفتوح', (d => d.open && d.until === '2026-12-24')(R.famAdmin('office', 'get', { caseId: 'B1001' }).data));
setC('B1001', 'منتهي', '2026-12-05');
t('منتهية من 15 يوم: الصفحة المفتوحة بتسكّر', R.familyGet(fL.token).auth);
t('منتهية من 15 يوم: الدخول من جديد مرفوض', !R.familyLogin('9000000001', 'abc123').ok);
t('النظام بيبيّن إنه وقف لحاله', R.famAdmin('office', 'get', { caseId: 'B1001' }).data.open === false);
setC('B1001', 'منتهي', '');
t('منتهية بدون تاريخ نهاية: موقّف', !R.familyLogin('9000000001', 'abc123').ok);
setC('B1001', 'شغّال', '2026-12-05');
t('مدّدتها ورجعت شغّالة: الدخول رجع بنفس كلمة السر', R.familyLogin('9000000001', 'abc123').ok);
setC('B1001', 'شغّال', '2026-12-30');

// رابط التسجيل (26/12)
for (const k in cache) delete cache[k];
const CH = sheets['Cases'].rows[0]; if (CH.indexOf('contractStatus') < 0) { CH.push('contractStatus'); sheets['Cases'].rows.slice(1).forEach(r => r[CH.length - 1] = '') }
t('رابط للأهل بدون عقد موقّع مرفوض', /يوقّعوا العقد/.test(R.famAdmin('office', 'invite', { caseId: 'B1002', nid: '9000000002' }).error || ''));
cs('B1002')[CH.indexOf('contractStatus')] = 'موقّع';
const iv = R.famAdmin('office', 'invite', { caseId: 'B1002', nid: '9000000002' });
t('رابط للأهل بيرجع كود طويل', iv.ok && iv.data.code.length >= 40);
t('الرابط بيعرض اسم المريض وآخر 4 من الرقم بس', (d => d.name === 'مريض ب' && d.nid === '******0002')(R.familyInvite(iv.data.code).data));
t('رابط غلط مرفوض', !R.familyInvite('x'.repeat(64)).ok && !R.familyInvite('').ok);
t('رابط الأهل ما بيفتح كرابط طاقم', !R.staffInvite(iv.data.code).ok);
t('كلمة سر سهلة مرفوضة', /أصعب/.test(R.familySetPw(iv.data.code, '123456').error || '') && /6/.test(R.familySetPw(iv.data.code, 'ab1').error || ''));
const sp = R.familySetPw(iv.data.code, 'Zarqa2026');
t('الأهل اختاروا كلمة السر ودخلوا فوراً', sp.ok && R.familyGet(sp.token).ok);
t('الرابط بيشتغل مرة وحدة بس', !R.familySetPw(iv.data.code, 'Other2026').ok);
t('بيدخلوا بعدين بكلمتهم', R.familyLogin('9000000002', 'Zarqa2026').ok);
t('كلمة السر مش محفوظة نص', !JSON.stringify(sheets.FamilyAccess.rows).includes('Zarqa2026'));
const iv2 = R.famAdmin('office', 'invite', { caseId: 'B1002', nid: '9000000002' }), iv3 = R.famAdmin('office', 'invite', { caseId: 'B1002', nid: '9000000002' });
t('رابط جديد بيبطّل القديم', !R.familyInvite(iv2.data.code).ok && R.familyInvite(iv3.data.code).ok);
props['INV_' + iv3.data.code] = JSON.stringify(Object.assign(JSON.parse(props['INV_' + iv3.data.code]), { exp: Date.now() - 1 }));
t('رابط بعد 48 ساعة مرفوض', !R.familySetPw(iv3.data.code, 'Zarqa2027').ok);
const sv = R.staffAdmin('office', 'invite', { staffId: 's2' });
t('رابط للطاقم', sv.ok && sv.data.code.length >= 40 && R.staffInvite(sv.data.code).data.name === 'ليلى');
t('رمز سهل مرفوض', /أصعب/.test(R.staffSetPin(sv.data.code, '111111').error || ''));
const ss2 = R.staffSetPin(sv.data.code, '٥٨٢٩٣٤');
t('الطاقم اختار رمزه (حتى بالأرقام العربية) ودخل', ss2.ok && R.staffGet(ss2.token).ok && R.staffLogin('0790000002', '582934').ok);
t('رابط لشخص «مش شغّال معنا» مرفوض', !R.staffAdmin('office', 'invite', { staffId: 's3' }).ok);
console.log(ok ? 'النتيجة: كله نجح' : 'في فشل'); process.exit(ok ? 0 : 1);
