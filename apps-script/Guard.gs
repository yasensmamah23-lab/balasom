/* ======================= قفل الأمان (29/12/2026) ======================= */
// 1) رقم الحالة ما بينعاد أبداً، وحذف الحالة بيوقف دخول أهلها وبيمسح ملاحظة المرافق.
// 2) تغيير رقم الشخص بملفه بيوقف دخول الرقم القديم.
// 3) ما بينعمل رابط دخول إذا رقم المرافق هو رقم أهل، أو رقم الأهل فاضي.
// 4) نفس الحفظ إذا انبعت مرتين (قطع النت) بينفّذ مرة وحدة.

/* ---- 1) أرقام الحالات ---- */
function caseNum_(x) { const m = String(x || '').match(/^B(\d{1,8})$/); return m ? Number(m[1]) : 0; }
// أكبر رقم انستعمل بأي وقت: الحالات، السجل (فيه المحذوفة)، دخول الأهل، والرقم المحفوظ
function nextCaseNo_() {
  let n = Math.max(1000, Number(props_().getProperty('LAST_CASE') || 0));
  readAll_('Cases').forEach(c => n = Math.max(n, caseNum_(c.id)));
  readAll_('Log').forEach(l => { if (l.entity === 'Cases') n = Math.max(n, caseNum_(l.entityId)); });
  famRows_().forEach(r => n = Math.max(n, caseNum_(r.caseId)));
  n++;
  props_().setProperty('LAST_CASE', String(n));
  return n;
}
function caseGone_(id) {
  const fs = famSheet_();
  famRows_().filter(r => r.caseId === id).forEach(r => fs.getRange(r._row, FAM_HEAD.indexOf('salt') + 1, 1, 3).setNumberFormat('@').setValues([['', '', 'لا']]));
  const ns = tqSheet_(TQ_NOTES, TQ_NOTES_HEAD);
  tqRows_(TQ_NOTES, TQ_NOTES_HEAD).filter(r => r.caseId === id).forEach(r => ns.getRange(r._row, TQ_NOTES_HEAD.indexOf('note') + 1).setValue(''));
  invDrop_('f', id);
}
function invDrop_(kind, id) {
  const all = props_().getProperties();
  Object.keys(all).forEach(k => { if (k.indexOf('INV_') === 0) { try { const o = JSON.parse(all[k]); if (o.k === kind && o.id === id) props_().deleteProperty(k); } catch (e) { } } });
}

/* ---- 2) تغيير رقم الشخص ---- */
// بيرجّع true إذا كان إله دخول برقم ثاني وانوقف
function staffPhoneSync_(staffId, phone, username) {
  if (!staffId || phone === undefined) return false;
  const r = tqRows_(TQ_SHEET, TQ_HEAD).find(x => x.staffId === staffId);
  if (!r || r.active === 'لا' || r.phone === tqPhone_(phone)) return false;
  tqSheet_(TQ_SHEET, TQ_HEAD).getRange(r._row, TQ_HEAD.indexOf('salt') + 1, 1, 3).setNumberFormat('@').setValues([['', '', 'لا']]);
  invDrop_('s', staffId);
  log_(username, 'تغيّر رقمه، فوقف دخول الرقم القديم', 'Staff', staffId);
  return true;
}

/* ---- 3) رقم المرافق ورقم الأهل ---- */
// آخر 9 أرقام، عشان +962 و07 يطلعوا نفس الرقم
function phoneKey_(x) { const d = tqPhone_(x).replace(/^0+/, ''); return d.length >= 7 ? d.slice(-9) : ''; }
function staffPhoneGuard_(staffId, phone) {
  const k = phoneKey_(phone), live = readAll_('Cases').filter(c => c.status !== 'ملغي');
  const hit = live.find(c => [c.reqPhone, c.reqPhone2].some(p => p && phoneKey_(p) === k));
  if (hit) throw new Error('🔒 هالرقم مكتوب رقم الأهل بحالة ' + (hit.ptName || hit.id) + '. تأكد لمين الرقم وصلّحه قبل ما تعمل رابط.');
  const empty = tqMyCases_(staffId).find(c => !phoneKey_(c.reqPhone));
  if (empty) throw new Error('🔒 رقم الأهل فاضي بحالة ' + (empty.ptName || empty.id) + '. عبّيه أول، عشان نتأكد إن الرقمين مش مخلوطين.');
}
function famPhoneGuard_(c) {
  const k = phoneKey_(c.reqPhone);
  if (!k) throw new Error('🔒 رقم الأهل فاضي بهالحالة. عبّيه أول.');
  const s = readAll_('Staff').find(x => phoneKey_(x.phone) === k) ;
  if (s) throw new Error('🔒 رقم الأهل بهالحالة هو نفسه رقم ' + s.name + ' من الطاقم. صلّحه أول.');
}

/* ---- 4) نفس الحفظ مرتين ---- */
// الصفحة بتبعت rid مع كل حفظ. إذا نفس الـrid وصل قبل: بنرجّع نفس الجواب بدون ما ننفّذ. بيتذكّر 6 ساعات
let RID_ = null;
function ridStart_(req) {
  RID_ = null;
  const rid = String(req && req.rid || ''); if (!/^[a-z0-9\-]{16,60}$/i.test(rid)) return null;
  const k = 'RID_' + rid + '_' + String((req.args || [])[0] || '').slice(0, 12), cache = CacheService.getScriptCache();
  const lock = LockService.getScriptLock(); let v = null;
  lock.waitLock(20000);
  try { v = cache.get(k); if (!v) cache.put(k, 'RUN', 120); } finally { lock.releaseLock(); }
  if (!v) { RID_ = k; return null; }
  for (let i = 0; v === 'RUN' && i < 15; i++) { Utilities.sleep(1000); v = cache.get(k); }
  return v && v !== 'RUN' ? v : JSON.stringify({ ok: false, pending: true, error: 'الحفظ الأول لسا ماشي. استنى شوي واكبس كمان مرة.' });
}
function ridEnd_(out) {
  if (RID_) {
    const cache = CacheService.getScriptCache();
    try { if (out && out.ok) cache.put(RID_, JSON.stringify(out), 21600); else cache.remove(RID_); } catch (e) { }
    RID_ = null;
  }
  return out;
}
