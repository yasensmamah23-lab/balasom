/* ======================= صورة الممرض/المرافق (طلب ياسين 31/12/2026) ======================= */
// اختيارية: الشخص بيحط صورته من صفحة الطاقم وبيوافق تطلع للأهل. ما بتطلع إلا بعد موافقة المكتب.
// - الصورة بتوصل مربعة وصغيرة (الصفحة بتصغّرها)، وبتنحفظ بورقة StaffPhotos. ما في ملف بدرايف ولا رابط عام.
// - live = المعتمدة، pending = بانتظار المكتب. صورة جديدة ما بتشيل المعتمدة لحد ما المكتب يوافق.
// - الشخص بيقدر يشيل صورته بأي وقت، وبتنمسح فوراً من الورقة.
// خطوة اللابتوب: ملف Photo + بقائمة doPost: marketPhotos (بدون دخول، زي marketList)، staffPhoto، photoAdmin + New version.

const PH_SHEET = 'StaffPhotos';
const PH_HEAD = ['staffId', 'live', 'pending', 'consentAt', 'updatedAt', 'updatedBy'];
const PH_MAX = 40000;        // خانة الشيت بتوسع 50 ألف حرف
const PH_MAX_DAY = 10;

function phOk_(x) { return typeof x === 'string' && x.length > 200 && x.length <= PH_MAX && /^data:image\/jpeg;base64,\/9j\/[A-Za-z0-9+\/]+={0,2}$/.test(x); }
function phRow_(staffId) { return mkRows_(PH_SHEET, PH_HEAD).find(r => r.staffId === staffId) || null; }
function phSave_(row, o) {
  if (row) mkSet_(PH_SHEET, PH_HEAD, row._row, o); else appendText_(mkSheet_(PH_SHEET, PH_HEAD), PH_HEAD.map(k => o[k]));
  CacheService.getScriptCache().remove('PH_LIST');
}

// 🌐 عامة (بدون دخول): صور اللي ظاهرين بالصفحة وصورتهم معتمدة بس، بالمفتاح العشوائي
function marketPhotos() {
  try {
    // الكاش: قائمة المفاتيح لحال، وكل صورة لحالها (حد الكاش 100 ألف للقيمة الوحدة)
    const cache = CacheService.getScriptCache(), hit = cache.get('PH_LIST');
    if (hit) {
      const keys = JSON.parse(hit), got = keys.length ? cache.getAll(keys.map(k => 'PH_I_' + k)) : {}, h = {};
      keys.forEach(k => { if (got['PH_I_' + k]) h[k] = got['PH_I_' + k]; });
      if (Object.keys(h).length === keys.length) return { ok: true, data: h };
    }
    const live = {}; mkRows_(PH_SHEET, PH_HEAD).forEach(r => { if (phOk_(r.live)) live[r.staffId] = r.live; });
    const act = {}; readAll_('Staff').forEach(s => { if (s.active !== 'لا') act[s.id] = 1; });
    const d = {}; mkRows_(MK_SHOW, MK_SHOW_HEAD).forEach(r => { if (r.show === 'نعم' && act[r.staffId] && live[r.staffId]) d[r.key] = live[r.staffId]; });
    Object.keys(d).forEach(k => cache.put('PH_I_' + k, d[k], 180));
    cache.put('PH_LIST', JSON.stringify(Object.keys(d)), 120);
    return { ok: true, data: d };
  } catch (e) { return { ok: false, error: 'صار خلل، جرّب بعد شوي' }; }
}

// 🔑 للشخص نفسه: get / set (img, agree) / del
function staffPhoto(token, action, p) {
  let a; try { a = tqAuth_(token); } catch (e) { return tqAuthFail_(); }
  p = p || {}; const id = a.s.s;
  try {
    if (action === 'get') {
      const r = phRow_(id);
      return { ok: true, data: { live: r && phOk_(r.live) ? r.live : '', pending: r && phOk_(r.pending) ? r.pending : '' } };
    }
    if (action !== 'set' && action !== 'del') return { ok: false, error: 'أمر مش معروف' };
    const cache = CacheService.getScriptCache(), kD = 'PH_' + id + '_' + today_(), nD = Number(cache.get(kD) || 0);
    if (action === 'set') {
      if (p.agree !== true) return { ok: false, error: 'لازم توافق إنه صورتك تطلع للأهل' };
      if (!phOk_(p.img)) return { ok: false, error: 'الصورة ما زبطت، جرّب صورة ثانية' };
      if (nD >= PH_MAX_DAY) return { ok: false, error: 'غيّرت الصورة كثير اليوم، جرّب بكرا' };
    }
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const r = phRow_(id), o = { staffId: id, live: '', pending: '', consentAt: '', updatedAt: now_(), updatedBy: 'الطاقم' };
      if (action === 'set') { o.live = r ? r.live : ''; o.pending = p.img; o.consentAt = now_(); cache.put(kD, String(nD + 1), 86400); }
      if (action === 'set' || r) phSave_(r, o);
    } finally { lock.releaseLock(); }
    log_('الطاقم', action === 'set' ? 'بعت صورة شخصية' : 'شال صورته الشخصية', 'Staff', id);
    return { ok: true, data: true };
  } catch (e) { return { ok: false, error: 'ما انحفظت، جرّب كمان شوي' }; }
}

// 🔒 للمكتب: list (مين بانتظار الموافقة) / get / ok (img = الصورة اللي شافها) / no / del
function photoAdmin(token, action, p) {
  let user; try { user = auth_(token); } catch (e) { return { ok: false, auth: true, error: 'ادخل من جديد' }; }
  p = p || {}; const id = String(p.staffId || '');
  try {
    if (action === 'list') {
      const wait = {}; mkRows_(PH_SHEET, PH_HEAD).forEach(r => { if (phOk_(r.pending)) wait[r.staffId] = 1; });
      return { ok: true, data: readAll_('Staff').filter(s => wait[s.id] && s.active !== 'لا').map(s => ({ id: s.id, name: s.name })) };
    }
    if (action === 'get') {
      const r = phRow_(id);
      return { ok: true, data: { live: r && phOk_(r.live) ? r.live : '', pending: r && phOk_(r.pending) ? r.pending : '' } };
    }
    if (['ok', 'no', 'del'].indexOf(action) < 0) return { ok: false, error: 'أمر مش معروف' };
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const r = phRow_(id); if (!r) return { ok: false, error: 'الصورة انشالت، حدّث الشاشة' };
      const o = { staffId: id, live: r.live, pending: '', consentAt: r.consentAt, updatedAt: now_(), updatedBy: user.username };
      if (action === 'ok') {
        if (!phOk_(r.pending) || r.pending !== p.img) return { ok: false, error: 'الصورة تغيّرت، حدّث الشاشة وشوفها من جديد' };
        o.live = r.pending;
      }
      if (action === 'del') { o.live = ''; o.consentAt = ''; }
      phSave_(r, o);
    } finally { lock.releaseLock(); }
    log_(user.username, action === 'ok' ? 'وافق على صورة' : action === 'no' ? 'رفض صورة' : 'شال صورة', 'Staff', id);
    return { ok: true, data: true };
  } catch (e) { return { ok: false, error: String(e.message || e) }; }
}
