/* ======================= صفحة الطاقم (المرافقين والممرضين) ======================= */
// المرافق أو الممرض بيدخل برقم موبايله + رمز من 6 أرقام بيعطيه إياه المركز، وبيشوف حالته بس.
// الرمز ما بينحفظ، بس بصمته. وكل الفلترة بتصير هون، مش بالصفحة.
// بيشوف: معلومات المريض، العنوان، التعليمات، دوامه، ملاحظات الإدارة، تقاريره، ورقم الإدارة.
// ما بيشوف أبداً: الأسعار، الدفعات، أجرته، رقم الأهل، ملاحظات المكتب، أو أي حالة مش إله.
// التقرير اليومي من الصفحة بينحفظ بنفس شيت فورم الممرضين، فبيطلع بالنظام وبصفحة الأهل زي الفورم بالزبط.

const TQ_SHEET = 'StaffAccess';
const TQ_HEAD = ['staffId', 'phone', 'salt', 'hash', 'active', 'updatedAt', 'updatedBy'];
const TQ_NOTES = 'StaffNotes';
const TQ_NOTES_HEAD = ['caseId', 'note', 'updatedAt', 'updatedBy'];
const TQ_SESSION_DAYS = 30;
const TQ_MAX_TRIES = 5;
const TQ_MAX_ALL = 30;
const TQ_LOCK_MIN = 15;
const TQ_MAX_REPORTS_DAY = 12;      // تقارير لكل شخص باليوم (حماية من التكرار)
const TQ_CASE_STATUS = ['مؤكد', 'شغّال'];
const TQ_OFFICE_PHONE = '0789188998';
const TQ_FIELDS = ['الحرارة (°C)', 'الضغط (مثال 120/80)', 'النبض', 'التنفس', 'نسبة الأكسجين %', 'السكر', 'مستوى الألم',
  'الوعي', 'الأكل والشرب', 'الإخراج', 'الجلد ومناطق الضغط', 'الحركة والتقليب', 'الأدوية اللي انعطت', 'التقييم العام', 'ملاحظات'];

function tqSheet_(name, head) {
  const ss = ss_();
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange(1, 1, 1, head.length).setValues([head]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function tqRows_(name, head) {
  const v = tqSheet_(name, head).getDataRange().getDisplayValues(); const h = v.shift();
  return v.filter(r => r.join('') !== '').map((r, i) => { const o = { _row: i + 2 }; h.forEach((k, j) => o[k] = r[j]); return o; });
}
// أي شكل للرقم (٠٧٩…، +962 7…، 00962 7…) بيصير 07XXXXXXXX
function tqPhone_(x) {
  let d = String(x || '').replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/\D/g, '');
  if (d.indexOf('00962') === 0) d = d.slice(5); else if (d.indexOf('962') === 0) d = d.slice(3);
  if (d.length === 9 && d[0] === '7') d = '0' + d;
  return d;
}
function tqPin_(x) { return String(x || '').replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/\D/g, ''); }
function tqStaff_(id) { return readAll_('Staff').find(s => s.id === id) || null; }

function staffLogin(phone, pin) {
  Utilities.sleep(400);
  phone = tqPhone_(phone); pin = tqPin_(pin);
  const bad = { ok: false, error: 'الرقم أو الرمز غلط' };
  if (phone.length !== 10 || pin.length !== 6) return bad;
  const cache = CacheService.getScriptCache();
  const kN = 'TT_' + phone, kAll = 'TT_ALL';
  const tN = Number(cache.get(kN) || 0), tAll = Number(cache.get(kAll) || 0);
  if (tN >= TQ_MAX_TRIES) return { ok: false, error: 'محاولات غلط كثير. جرّب بعد ربع ساعة، أو احكي مع المركز.' };
  if (tAll >= TQ_MAX_ALL) Utilities.sleep(2000);   // ضغط عام: بنبطّئ بس، ما بنسكّر على كل الطاقم
  const hit = tqRows_(TQ_SHEET, TQ_HEAD).filter(r => r.phone === phone && r.active !== 'لا' && r.hash)
    .filter(r => { const s = tqStaff_(r.staffId); return s && s.active !== 'لا'; })
    .find(r => hash_(r.salt, pin) === r.hash);
  if (!hit) {
    lockBump_(cache, [kN, kAll], TQ_LOCK_MIN * 60);
    return bad;
  }
  cache.remove(kN);
  const token = Utilities.getUuid() + Utilities.getUuid();
  props_().setProperty('TQ_' + token, JSON.stringify({ s: hit.staffId, p: phone, h: hit.hash.slice(0, 16), exp: Date.now() + TQ_SESSION_DAYS * 86400000 }));
  tqClean_();
  sessCap_('TQ_', 's', hit.staffId, 3);
  log_('الطاقم', 'دخول صفحة الطاقم', 'Staff', hit.staffId);
  return { ok: true, token };
}

function tqClean_() {
  const all = props_().getProperties();
  Object.keys(all).forEach(k => {
    if (k.indexOf('TQ_') === 0) { try { if (JSON.parse(all[k]).exp < Date.now()) props_().deleteProperty(k); } catch (e) { props_().deleteProperty(k); } }
  });
}

// الجلسة بتوقف لحالها إذا المركز غيّر الرمز أو وقّف الدخول أو صار الشخص «مش شغّال معنا»
function tqAuth_(token) {
  const raw = token && props_().getProperty('TQ_' + token);
  if (!raw) throw new Error('AUTH');
  const s = JSON.parse(raw);
  if (s.exp < Date.now()) { props_().deleteProperty('TQ_' + token); throw new Error('AUTH'); }
  const row = tqRows_(TQ_SHEET, TQ_HEAD).find(r => r.staffId === s.s && r.phone === s.p && r.active !== 'لا' && String(r.hash).slice(0, 16) === s.h);
  const st = tqStaff_(s.s);
  if (!row || !st || st.active === 'لا') { props_().deleteProperty('TQ_' + token); throw new Error('AUTH'); }
  return { s, staff: st };
}
const tqAuthFail_ = () => ({ ok: false, auth: true, error: 'خلصت الجلسة، ادخل من جديد' });

function tqMyCases_(staffId) { return readAll_('Cases').filter(c => c.staffId === staffId && TQ_CASE_STATUS.indexOf(c.status) >= 0); }

function staffGet(token) {
  let a; try { a = tqAuth_(token); } catch (e) { return tqAuthFail_(); }
  try {
    const st = settings_();
    const notes = tqRows_(TQ_NOTES, TQ_NOTES_HEAD);
    const reps = formRows_(st.nurseSheet);
    const cases = tqMyCases_(a.s.s).map(c => {
      const shift = c.serviceType === 'visit' ? 'زيارة: ' + (c.visitProc || '') :
        (String(c.shift) === '24' ? 'مقيم 24 ساعة' : 'شفت ' + c.shift + ' ساعات');
      const n = notes.find(x => x.caseId === c.id);
      const mine = reps.filter(r => String(r['رقم الحالة']).trim() === c.id)
        .map(r => ({ date: parseFormDate_(r['تاريخ التقرير']) || parseFormDate_(r['Timestamp'] || r['طابع زمني']), items: TQ_FIELDS.filter(k => k in r && String(r[k]).trim()).map(k => [k, r[k]]) }))
        .sort((x, y) => x.date < y.date ? 1 : -1).slice(0, 30);
      return {
        id: c.id, status: c.status, name: c.ptName, gender: c.ptGender, age: c.ptAge, diagnosis: c.ptDiagnosis, chronic: c.ptChronic,
        meds: c.ptMeds, allergy: c.ptAllergy, mobility: c.ptMobility, devices: c.ptDevices,
        area: c.ptArea, address: c.ptAddress, location: c.ptLocation, homeNotes: c.homeNotes,
        shift, startDate: c.startDate, endDate: c.endDate, note: n ? n.note : '', reports: mine
      };
    });
    return { ok: true, data: { me: { name: a.staff.name, type: a.staff.type }, office: TQ_OFFICE_PHONE, today: today_(), cases } };
  } catch (e) { return { ok: false, error: 'صار خلل بسيط، جرّب كمان شوي' }; }
}

// التقرير اليومي: بينحفظ كسطر جديد بشيت فورم الممرضين، بنفس أسماء الأعمدة
function staffReport(token, caseId, rep) {
  let a; try { a = tqAuth_(token); } catch (e) { return tqAuthFail_(); }
  try {
    rep = rep || {}; caseId = String(caseId || '');
    const c = tqMyCases_(a.s.s).find(x => x.id === caseId);
    if (!c) return { ok: false, error: 'هاي الحالة مش إلك، أو خلصت. احكي مع المركز.' };
    if (rep.agree !== true) return { ok: false, error: 'لازم توافق على الإقرار' };
    const vals = {}; let filled = 0;
    TQ_FIELDS.forEach(k => { let v = String(rep[k] == null ? '' : rep[k]).trim().slice(0, 1000); if (/^[=+\-@]/.test(v)) v = '\u200B' + v; vals[k] = v; if (v) filled++; });
    if (!vals['التقييم العام']) return { ok: false, error: 'اكتب التقييم العام' };
    if (filled < 3) return { ok: false, error: 'عبّي التقرير أكثر لو سمحت' };
    const day = /^\d{4}-\d{2}-\d{2}$/.test(String(rep.date || '')) ? rep.date : today_();
    if (day > today_()) return { ok: false, error: 'تاريخ التقرير ما بصير يكون بكرا' };
    const t0 = new Date(today_() + 'T00:00:00Z'); t0.setUTCDate(t0.getUTCDate() - 7);
    const minDay = t0.toISOString().slice(0, 10);
    if (day < minDay) return { ok: false, error: 'التقرير لازم يكون عن آخر أسبوع. للأقدم احكي مع المركز.' };
    if (c.startDate && day < c.startDate) return { ok: false, error: 'التاريخ قبل ما تبلّش الحالة' };
    const cache = CacheService.getScriptCache(); const kD = 'TR_' + a.s.s + '_' + today_();
    const nD = Number(cache.get(kD) || 0);
    if (nD >= TQ_MAX_REPORTS_DAY) return { ok: false, error: 'بعتت تقارير كثير اليوم. احكي مع المركز.' };
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const st = settings_();
      const sh = ss_().getSheetByName(st.nurseSheet);
      if (!sh) return { ok: false, error: 'صار خلل بسيط، احكي مع المركز' };
      const head = sh.getDataRange().getDisplayValues()[0] || [];
      const p = day.split('-'), dmy = p[2] + '/' + p[1] + '/' + p[0];
      const name = a.staff.name || '';
      const row = head.map(h => {
        if (h === 'Timestamp' || h === 'طابع زمني') return Utilities.formatDate(new Date(), 'Asia/Amman', 'dd/MM/yyyy HH:mm:ss');
        if (h === 'رقم الحالة') return c.id;
        if (h === 'اسم الممرض / المرافق') return name;
        if (h === 'تاريخ التقرير') return dmy;
        if (h.indexOf('الإقرار') === 0) return 'أقر أنا ' + name + ' أن المعلومات بهالتقرير صحيحة وأني قدّمت الرعاية المذكورة فيه.';
        if (h.indexOf('التوقيع') === 0) return name;
        if (h in vals) return vals[h];
        return '';
      });
      appendText_(sh, row);
    } finally { lock.releaseLock(); }
    cache.put(kD, String(nD + 1), 86400);
    log_('الطاقم', 'تقرير يومي من صفحة الطاقم', 'Cases', c.id);
    return { ok: true, data: true };
  } catch (e) { return { ok: false, error: 'ما انحفظ التقرير، جرّب كمان شوي' }; }
}

function staffChangePin(token, oldPin, newPin) {
  let a; try { a = tqAuth_(token); } catch (e) { return tqAuthFail_(); }
  oldPin = tqPin_(oldPin); newPin = tqPin_(newPin);
  const cache = CacheService.getScriptCache(), kC = 'TC_' + a.s.s;
  if (Number(cache.get(kC) || 0) >= TQ_MAX_TRIES) return { ok: false, error: 'محاولات غلط كثير. جرّب بعد ربع ساعة.' };
  if (newPin.length !== 6) return { ok: false, error: 'الرمز الجديد لازم يكون 6 أرقام' };
  if (/^(\d)\1{5}$/.test(newPin) || '0123456789'.indexOf(newPin) >= 0 || '9876543210'.indexOf(newPin) >= 0) return { ok: false, error: 'اختار رمز أصعب شوي' };
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const sh = tqSheet_(TQ_SHEET, TQ_HEAD);
    const r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === a.s.s);
    if (!r || hash_(r.salt, oldPin) !== r.hash) { lockBump_(cache, [kC], TQ_LOCK_MIN * 60); return { ok: false, error: 'الرمز القديم غلط' } }
    const salt = Utilities.getUuid(), hash = hash_(salt, newPin);
    sh.getRange(r._row, TQ_HEAD.indexOf('salt') + 1, 1, 2).setNumberFormat('@').setValues([[salt, hash]]);
    props_().deleteProperty('TQ_' + token);
    const t = Utilities.getUuid() + Utilities.getUuid();
    props_().setProperty('TQ_' + t, JSON.stringify({ s: a.s.s, p: a.s.p, h: hash.slice(0, 16), exp: Date.now() + TQ_SESSION_DAYS * 86400000 }));
    log_('الطاقم', 'غيّر رمز صفحة الطاقم', 'Staff', a.s.s);
    return { ok: true, token: t };
  } finally { lock.releaseLock(); }
}

function staffLogout(token) { if (token) props_().deleteProperty('TQ_' + token); return { ok: true }; }

/* ---- من النظام (ياسين ومهند بس) ---- */
// get / set / off: دخول الشخص. noteGet / noteSet: ملاحظة الإدارة للمرافق على حالة.
function staffAdmin(token, action, p) {
  try {
    const user = auth_(token); p = p || {};
    if (action === 'noteGet') {
      const n = tqRows_(TQ_NOTES, TQ_NOTES_HEAD).find(x => x.caseId === String(p.caseId || ''));
      return { ok: true, data: n ? n.note : '' };
    }
    if (action === 'get') {
      const r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === String(p.staffId || ''));
      return { ok: true, data: r ? { phone: r.phone, active: r.active, hasPin: !!r.hash, updatedAt: r.updatedAt } : null };
    }
    if (['set', 'off', 'noteSet', 'invite'].indexOf(action) < 0) throw new Error('أمر غير معروف');
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      if (action === 'noteSet') {
        const caseId = String(p.caseId || '');
        if (!readAll_('Cases').some(x => x.id === caseId)) throw new Error('الحالة مش موجودة');
        const note = String(p.note || '').trim().slice(0, 1500);
        const sh = tqSheet_(TQ_NOTES, TQ_NOTES_HEAD); const r = tqRows_(TQ_NOTES, TQ_NOTES_HEAD).find(x => x.caseId === caseId);
        const vals = [caseId, note, now_(), user.username];
        if (r) sh.getRange(r._row, 1, 1, vals.length).setNumberFormat('@').setValues([vals]); else appendText_(sh, vals);
        log_(user.username, 'ملاحظة للمرافق', 'Cases', caseId);
        return { ok: true, data: true };
      }
      const staffId = String(p.staffId || '');
      const s = tqStaff_(staffId);
      if (!s) throw new Error('الشخص مش موجود بالطاقم');
      const sh = tqSheet_(TQ_SHEET, TQ_HEAD); const r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === staffId);
      if (action === 'off') {
        if (r) sh.getRange(r._row, TQ_HEAD.indexOf('active') + 1).setValue('لا');
        log_(user.username, 'وقف دخول الطاقم', 'Staff', staffId);
        return { ok: true, data: true };
      }
      const phone = tqPhone_(p.phone || s.phone);
      if (phone.length !== 10 || phone.indexOf('07') !== 0) throw new Error('رقم الموبايل لازم يكون 10 أرقام ويبلّش بـ 07');
      if (tqRows_(TQ_SHEET, TQ_HEAD).some(x => x.phone === phone && x.staffId !== staffId && x.active !== 'لا')) throw new Error('هالرقم مستعمل لشخص ثاني بالطاقم');
      const pin = action === 'invite' ? '' : tqPin_(p.pin);
      if (pin && pin.length !== 6) throw new Error('الرمز لازم يكون 6 أرقام');
      if (action === 'set' && !pin && !(r && r.hash)) throw new Error('اعمل رمز للدخول');
      if (action === 'invite' && s.active === 'لا') throw new Error('مكتوب «مش شغّال معنا»');
      if (phone !== tqPhone_(s.phone)) throw new Error('الرقم مش نفس اللي بملفه. صلّحه من «تعديل» أول.');
      staffPhoneGuard_(staffId, phone);   // Guard.gs
      const row = { staffId, phone, salt: r ? r.salt : '', hash: r ? r.hash : '', active: 'نعم', updatedAt: now_(), updatedBy: user.username };
      if (pin) { row.salt = Utilities.getUuid(); row.hash = hash_(row.salt, pin); }
      const vals = TQ_HEAD.map(h => row[h]);
      if (r) sh.getRange(r._row, 1, 1, vals.length).setNumberFormat('@').setValues([vals]);
      else appendText_(sh, vals);
      log_(user.username, action === 'invite' ? 'رابط تسجيل للطاقم' : pin ? 'رمز صفحة الطاقم' : 'دخول الطاقم', 'Staff', staffId);
      return { ok: true, data: action === 'invite' ? { phone, code: invNew_('s', staffId) } : { phone } };
    } finally { lock.releaseLock(); }
  } catch (e) {
    if (String(e.message) === 'AUTH') return { ok: false, auth: true, error: 'انتهت الجلسة، ادخل من جديد' };
    return { ok: false, error: String(e.message || e) };
  }
}
