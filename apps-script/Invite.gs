/* ======================= رابط التسجيل (للأهل والطاقم) ======================= */
// قرار ياسين 26/12: كل واحد بيختار كلمة السر أو الرمز بنفسه.
// المكتب بيكبس «ابعت رابط التسجيل» ← بيروح على الواتساب للرقم المسجّل عندنا (هيك بنتأكد إنه صاحب الرقم)
// ← بيفتحه وبيختار كلمة سره. الرابط بيشتغل مرة وحدة وبيخلص بعد 48 ساعة. نسي كلمة السر؟ رابط جديد.

const INV_HOURS = 48;
const INV_BAD_ALL = 30;   // روابط غلط كثير من كل الناس ← بنبطّئ

function invNew_(kind, id) {
  const all = props_().getProperties();
  Object.keys(all).forEach(k => {   // رابط واحد شغّال لكل شخص، والقديم بيبطل
    if (k.indexOf('INV_') === 0) { try { const o = JSON.parse(all[k]); if ((o.k === kind && o.id === id) || o.exp < Date.now()) props_().deleteProperty(k) } catch (e) { props_().deleteProperty(k) } }
  });
  const code = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, '');
  props_().setProperty('INV_' + code, JSON.stringify({ k: kind, id: id, exp: Date.now() + INV_HOURS * 3600000 }));
  return code;
}
function invGet_(code, kind) {
  code = String(code || '').replace(/[^a-z0-9]/gi, '');
  const cache = CacheService.getScriptCache();
  if (Number(cache.get('INV_BAD') || 0) >= INV_BAD_ALL) Utilities.sleep(2000);
  const raw = code.length >= 40 && props_().getProperty('INV_' + code);
  let o = null; try { o = raw ? JSON.parse(raw) : null } catch (e) { }
  if (o && o.exp < Date.now()) { props_().deleteProperty('INV_' + code); o = null }
  if (!o || o.k !== kind) { lockBump_(cache, ['INV_BAD'], 15 * 60); return null }
  o.code = code; return o;
}
const invBad_ = () => ({ ok: false, error: 'الرابط خلص أو مش صحيح. اطلبوا رابط جديد من المركز: 0789188998' });
const invFirst_ = x => String(x || '').trim().split(/\s+/)[0] || '';

/* ---- الأهل ---- */
function familyInvite(code) {
  const inv = invGet_(code, 'f'); if (!inv) return invBad_();
  const c = readAll_('Cases').find(x => x.id === inv.id);
  const r = famRows_().find(x => x.caseId === inv.id);
  if (!famOpen_(c) || !r || r.active === 'لا') return invBad_();
  return { ok: true, data: { name: String(c.ptName || '').trim(), nid: '******' + String(r.nid).slice(-4) } };
}
function familySetPw(code, pw) {
  pw = String(pw || '');
  if (pw.length < 6) return { ok: false, error: 'كلمة السر لازم تكون 6 أحرف أو أرقام على الأقل' };
  if (/^(.)\1+$/.test(pw) || ['123456', '1234567', '12345678', '123456789', '654321', 'password', 'qwerty'].indexOf(pw.toLowerCase()) >= 0) return { ok: false, error: 'اختاروا كلمة سر أصعب شوي' };
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const inv = invGet_(code, 'f'); if (!inv) return invBad_();
    const c = readAll_('Cases').find(x => x.id === inv.id);
    const r = famRows_().find(x => x.caseId === inv.id);
    if (!famOpen_(c) || !r || r.active === 'لا') return invBad_();
    const salt = Utilities.getUuid(), hash = hash_(salt, pw);
    famSheet_().getRange(r._row, FAM_HEAD.indexOf('salt') + 1, 1, 2).setNumberFormat('@').setValues([[salt, hash]]);
    props_().deleteProperty('INV_' + inv.code);
    const token = Utilities.getUuid() + Utilities.getUuid();
    props_().setProperty('F_' + token, JSON.stringify({ c: inv.id, n: r.nid, h: hash.slice(0, 16), exp: Date.now() + FAM_SESSION_DAYS * 86400000 }));
    famClean_(); sessCap_('F_', 'c', inv.id, 3);
    log_('الأهل', 'الأهل اختاروا كلمة السر', 'Cases', inv.id);
    return { ok: true, token };
  } finally { lock.releaseLock(); }
}

/* ---- الطاقم ---- */
function staffInvite(code) {
  const inv = invGet_(code, 's'); if (!inv) return invBad_();
  const s = tqStaff_(inv.id), r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === inv.id);
  if (!s || s.active === 'لا' || !r || r.active === 'لا') return invBad_();
  return { ok: true, data: { name: invFirst_(s.name), phone: r.phone } };
}
function staffSetPin(code, pin) {
  pin = tqPin_(pin);
  if (pin.length !== 6) return { ok: false, error: 'الرمز لازم يكون 6 أرقام' };
  if (/^(\d)\1{5}$/.test(pin) || '0123456789'.indexOf(pin) >= 0 || '9876543210'.indexOf(pin) >= 0) return { ok: false, error: 'اختار رمز أصعب شوي' };
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const inv = invGet_(code, 's'); if (!inv) return invBad_();
    const s = tqStaff_(inv.id), r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === inv.id);
    if (!s || s.active === 'لا' || !r || r.active === 'لا') return invBad_();
    const salt = Utilities.getUuid(), hash = hash_(salt, pin);
    tqSheet_(TQ_SHEET, TQ_HEAD).getRange(r._row, TQ_HEAD.indexOf('salt') + 1, 1, 2).setNumberFormat('@').setValues([[salt, hash]]);
    props_().deleteProperty('INV_' + inv.code);
    const token = Utilities.getUuid() + Utilities.getUuid();
    props_().setProperty('TQ_' + token, JSON.stringify({ s: inv.id, p: r.phone, h: hash.slice(0, 16), exp: Date.now() + TQ_SESSION_DAYS * 86400000 }));
    tqClean_(); sessCap_('TQ_', 's', inv.id, 3);
    log_('الطاقم', 'اختار رمز صفحة الطاقم', 'Staff', inv.id);
    return { ok: true, token };
  } finally { lock.releaseLock(); }
}
