/* ======================= صفحة الأهل ======================= */
// الأهل بيدخلوا بالرقم الوطني للمريض + كلمة سر من المركز، وبيشوفوا مريضهم بس.
// كلمة السر ما بتنحفظ، بس بصمتها. وكل الفلترة بتصير هون، مش بالصفحة.
// الأهل بيشوفوا: معلومات المريض، التقارير اليومية، السعر، المدفوع، الضايل والدفعات الجاية. بس هيك.

const FAM_SHEET = 'FamilyAccess';
const FAM_HEAD = ['caseId', 'nid', 'salt', 'hash', 'active', 'updatedAt', 'updatedBy'];
const FAM_SESSION_DAYS = 7;      // بعدها بيدخلوا من جديد
const FAM_MAX_TRIES = 5;         // محاولات غلط لنفس الرقم الوطني
const FAM_MAX_ALL = 30;          // محاولات غلط لكل الأرقام مع بعض
const FAM_LOCK_MIN = 15;         // مدة التوقيف بالدقايق
const FAM_REPORT_FIELDS = ['الحرارة (°C)', 'الضغط (مثال 120/80)', 'النبض', 'التنفس', 'نسبة الأكسجين %', 'السكر', 'مستوى الألم',
  'الوعي', 'الأكل والشرب', 'الإخراج', 'الجلد ومناطق الضغط', 'الحركة والتقليب', 'الأدوية اللي انعطت', 'التقييم العام', 'ملاحظات'];
const FAM_NO_STATUS = ['استفسار', 'ملغي'];   // بهدول الأهل ما بيدخلوا
const FAM_GRACE_DAYS = 14;       // بعد نهاية الحالة، الأهل بيضلّوا يشوفوا آخر التقارير والحساب 14 يوم وبعدها الدخول بيوقف لحاله

// هل الأهل بيقدروا يدخلوا على هالحالة اليوم؟ (قرار 26/12: الدخول بيوقف لحاله بعد نهاية الحالة)
// الحالة «منتهي» وفات على آخر يوم فيها أكثر من 14 يوم ← بيوقف. إذا مدّدتها ورجعت شغّالة ← بيرجع لحاله بنفس كلمة السر.
function famOpen_(c) {
  if (!c || FAM_NO_STATUS.indexOf(c.status) >= 0) return false;
  if (c.status !== 'منتهي') return true;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(c.endDate || ''))) return false;
  const d = new Date(c.endDate + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + FAM_GRACE_DAYS);
  return today_() <= d.toISOString().slice(0, 10);
}
// آخر يوم بيقدر الأهل يدخلوا فيه (للحالة المنتهية بس)
function famUntil_(c) {
  if (!c || c.status !== 'منتهي' || !/^\d{4}-\d{2}-\d{2}$/.test(String(c.endDate || ''))) return '';
  const d = new Date(c.endDate + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + FAM_GRACE_DAYS);
  return d.toISOString().slice(0, 10);
}

function famSheet_() {
  const ss = ss_();
  let sh = ss.getSheetByName(FAM_SHEET);
  if (!sh) {
    sh = ss.insertSheet(FAM_SHEET);
    sh.getRange(1, 1, 1, FAM_HEAD.length).setValues([FAM_HEAD]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function famRows_() {
  const v = famSheet_().getDataRange().getDisplayValues(); const head = v.shift();
  return v.filter(r => r.join('') !== '').map((r, i) => { const o = { _row: i + 2 }; head.forEach((h, j) => o[h] = r[j]); return o; });
}
function famNid_(x) { return String(x || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/\D/g, ''); }

function familyLogin(nid, pw) {
  Utilities.sleep(400);
  nid = famNid_(nid); pw = String(pw || '');
  const bad = { ok: false, error: 'الرقم الوطني أو كلمة السر غلط' };
  if (nid.length !== 10 || !pw) return bad;
  const cache = CacheService.getScriptCache();
  const kN = 'FT_' + nid, kAll = 'FT_ALL';
  const tN = Number(cache.get(kN) || 0), tAll = Number(cache.get(kAll) || 0);
  if (tN >= FAM_MAX_TRIES) return { ok: false, error: 'محاولات غلط كثير. جرّبوا بعد ربع ساعة، أو احكوا مع المركز.' };
  if (tAll >= FAM_MAX_ALL) Utilities.sleep(2000);   // ضغط عام: بنبطّئ بس، ما بنسكّر على كل الأهل (مراجعة 26/12)
  const cases = readAll_('Cases');
  const hit = famRows_().filter(r => r.nid === nid && r.active !== 'لا' && r.hash)
    .filter(r => cases.some(c => c.id === r.caseId && famOpen_(c)))
    .find(r => hash_(r.salt, pw) === r.hash);
  if (!hit) {
    lockBump_(cache, [kN, kAll], FAM_LOCK_MIN * 60);
    return bad;
  }
  cache.remove(kN);
  const token = Utilities.getUuid() + Utilities.getUuid();
  props_().setProperty('F_' + token, JSON.stringify({ c: hit.caseId, n: nid, h: hit.hash.slice(0, 16), exp: Date.now() + FAM_SESSION_DAYS * 86400000 }));
  famClean_();
  sessCap_('F_', 'c', hit.caseId, 3);
  log_('الأهل', 'دخول الأهل', 'Cases', hit.caseId);
  return { ok: true, token };
}

/* ---- مشترك بين صفحة الأهل وصفحة الطاقم (مراجعة الأمان 26/12) ---- */
// عدّاد المحاولات الغلط تحت قفل، عشان المحاولات المتوازية ما تفلت من الحد
function lockBump_(cache, keys, ttl) {
  const lock = LockService.getScriptLock();
  try { lock.waitLock(5000) } catch (e) { }
  try { keys.forEach(k => cache.put(k, String(Number(cache.get(k) || 0) + 1), ttl)) } finally { try { lock.releaseLock() } catch (e) { } }
}
// بنخلي آخر [keep] جلسات بس لنفس الشخص، عشان ما تمتلي خزنة الجلسات
function sessCap_(prefix, field, id, keep) {
  const all = props_().getProperties(), mine = [];
  Object.keys(all).forEach(k => { if (k.indexOf(prefix) === 0) { try { const o = JSON.parse(all[k]); if (String(o[field]) === String(id)) mine.push([k, o.exp]) } catch (e) { } } });
  mine.sort((a, b) => b[1] - a[1]).slice(keep).forEach(x => props_().deleteProperty(x[0]));
}

function famClean_() {
  const all = props_().getProperties();
  Object.keys(all).forEach(k => {
    if (k.indexOf('F_') === 0) { try { if (JSON.parse(all[k]).exp < Date.now()) props_().deleteProperty(k); } catch (e) { props_().deleteProperty(k); } }
  });
}

// الجلسة بتوقف لحالها إذا المركز غيّر كلمة السر أو وقّف الدخول
function famAuth_(token) {
  const raw = token && props_().getProperty('F_' + token);
  if (!raw) throw new Error('AUTH');
  const s = JSON.parse(raw);
  if (s.exp < Date.now()) { props_().deleteProperty('F_' + token); throw new Error('AUTH'); }
  const row = famRows_().find(r => r.caseId === s.c && r.nid === s.n && r.active !== 'لا' && String(r.hash).slice(0, 16) === s.h);
  if (!row) { props_().deleteProperty('F_' + token); throw new Error('AUTH'); }
  return s;
}

function familyGet(token) {
  let s;
  try { s = famAuth_(token); } catch (e) { return { ok: false, auth: true, error: 'خلصت الجلسة، ادخلوا من جديد' }; }
  try {
    const st = settings_();
    const c = readAll_('Cases').find(x => x.id === s.c);
    if (!famOpen_(c)) return { ok: false, auth: true, error: 'الدخول مش متاح هلأ، احكوا مع المركز' };
    const mine = name => readAll_(name).filter(x => x.caseId === c.id);
    const pays = mine('Payments');
    const fin = caseFinance_(c, mine('Installments'), pays, mine('Leaves'), []);
    const service = c.serviceType === 'visit' ? 'زيارة تمريضية: ' + (c.visitProc || '') :
      (c.serviceType === 'nurse' ? 'ممرض مرخّص' : 'مرافق') + ' — ' + (String(c.shift) === '24' ? 'مقيم 24 ساعة' : 'شفت ' + c.shift + ' ساعات');
    const reports = formRows_(st.nurseSheet).filter(r => String(r['رقم الحالة']).trim() === c.id)
      .map(r => ({
        date: parseFormDate_(r['تاريخ التقرير']) || parseFormDate_(r['Timestamp'] || r['طابع زمني']),
        items: FAM_REPORT_FIELDS.filter(k => k in r).map(k => [k, r[k]])
      }))
      .sort((a, b) => a.date < b.date ? 1 : -1).slice(0, 60);
    return {
      ok: true, data: {
        pt: {
          name: c.ptName, age: c.ptAge, diagnosis: c.ptDiagnosis, chronic: c.ptChronic, meds: c.ptMeds, allergy: c.ptAllergy,
          mobility: c.ptMobility, devices: c.ptDevices, service, startDate: c.startDate, endDate: c.endDate
        },
        fin: {
          total: fin.total, paid: fin.paid, remaining: Math.max(0, fin.remaining), label: c.pkgLabel || '',
          due: fin.schedule.filter(i => i.left > 0.001).map(i => ({ date: i.dueDate, amount: i.left })),
          payments: pays.slice().sort((a, b) => a.date < b.date ? 1 : -1).map(p => ({ date: p.date, amount: num_(p.amount) }))
        },
        reports
      }
    };
  } catch (e) { return { ok: false, error: 'صار خلل بسيط، جرّبوا كمان شوي' }; }
}

function familyLogout(token) { if (token) props_().deleteProperty('F_' + token); return { ok: true }; }

/* ---- من النظام (ياسين ومهند بس): الرقم الوطني وكلمة سر الأهل لكل حالة ---- */
function famAdmin(token, action, p) {
  try {
    const user = auth_(token); p = p || {};
    const caseId = String(p.caseId || '');
    if (action === 'get') {
      const r = famRows_().find(x => x.caseId === caseId);
      const c = readAll_('Cases').find(x => x.id === caseId);
      return { ok: true, data: r ? { nid: r.nid, active: r.active, hasPw: !!r.hash, updatedAt: r.updatedAt, open: famOpen_(c), until: famUntil_(c) } : null };
    }
    if (['set', 'off', 'invite'].indexOf(action) < 0) throw new Error('أمر غير معروف');
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const cs = readAll_('Cases').find(x => x.id === caseId);
      if (!cs) throw new Error('الحالة مش موجودة');
      if (action === 'invite') {   // رابط التسجيل (26/12): لازم العقد موقّع والحالة شغّالة
        if (cs.contractStatus !== 'موقّع') throw new Error('لازم الأهل يوقّعوا العقد أول');
        if (!famOpen_(cs)) throw new Error('الحالة مش شغّالة، فالأهل ما بيقدروا يدخلوا');
      }
      if (action !== 'off') famPhoneGuard_(cs);   // Guard.gs
      const sh = famSheet_(); const r = famRows_().find(x => x.caseId === caseId);
      if (action === 'off') {
        if (r) sh.getRange(r._row, FAM_HEAD.indexOf('active') + 1).setValue('لا');
        log_(user.username, 'وقف دخول الأهل', 'Cases', caseId);
        return { ok: true, data: true };
      }
      const nid = famNid_(p.nid);
      if (nid.length !== 10) throw new Error('الرقم الوطني لازم يكون 10 أرقام');
      const pw = action === 'invite' ? '' : String(p.pw || '');
      if (pw && pw.length < 6) throw new Error('كلمة سر الأهل لازم 6 أحرف على الأقل');
      if (action === 'set' && !pw && !(r && r.hash)) throw new Error('اعمل كلمة سر للأهل');
      const row = { caseId, nid, salt: r ? r.salt : '', hash: r ? r.hash : '', active: 'نعم', updatedAt: now_(), updatedBy: user.username };
      if (pw) { row.salt = Utilities.getUuid(); row.hash = hash_(row.salt, pw); }
      const vals = FAM_HEAD.map(h => row[h]);
      if (r) sh.getRange(r._row, 1, 1, vals.length).setNumberFormat('@').setValues([vals]);
      else appendText_(sh, vals);
      log_(user.username, action === 'invite' ? 'رابط تسجيل للأهل' : pw ? 'كلمة سر الأهل' : 'دخول الأهل', 'Cases', caseId);
      return { ok: true, data: action === 'invite' ? { code: invNew_('f', caseId) } : true };
    } finally { lock.releaseLock(); }
  } catch (e) {
    if (String(e.message) === 'AUTH') return { ok: false, auth: true, error: 'انتهت الجلسة، ادخل من جديد' };
    return { ok: false, error: String(e.message || e) };
  }
}
