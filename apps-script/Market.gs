/* ======================= صفحة «اطلب ممرض» (طلب ياسين 30/12/2026، خيار ج) ======================= */
// الأهل بيشوفوا طاقم بلسم المتاح بدون أرقام، وبيطلبوا. الطلب بيوصل لبلسم بس (مش للممرض).
// - ما حدا بيطلع بالصفحة إلا إذا ياسين/مهند علّموه «يظهر» (يعني وافق الممرض). ورقة MarketShow.
// - بيطلع: الاسم الأول، النوع، التخصص، المحافظة، التقييم، متاح أو لا. **ما في رقم ولا اسم كامل ولا صورة ولا id حقيقي.**
// - الطلب بينحفظ بورقة MarketRequests، وبالنظام بيطلع تنبيه «طلب جديد من الموقع» مع زر «حوّله لحالة».
// - حماية: خانة فخ للروبوتات، حد طلبات لكل رقم ولكل الصفحة، طول محدود، وكل إشي بينحفظ كنص.
// - كبسات الواتساب والاتصال (31/12): marketClick بتحفظ سجل بورقة MarketClicks. **بدون اسم ولا رقم الأهل.**
// خطوة اللابتوب: ملف Market مطابق + أسماء marketList وmarketRequest وmarketAdmin بقائمة doPost + New version.
// خطوة اللابتوب للكبسات: نفس الملف مطابق + marketClick بقائمة doPost **بدون دخول** (جنب marketRequest) + New version.

const MK_SHOW = 'MarketShow';
const MK_SHOW_HEAD = ['staffId', 'key', 'show', 'by', 'at'];
const MK_REQ = 'MarketRequests';
const MK_REQ_HEAD = ['id', 'at', 'name', 'phone', 'area', 'service', 'shift', 'startDate', 'pick', 'pickStaffId', 'note', 'status', 'caseId', 'by', 'doneAt'];
const MK_CLK = 'MarketClicks';
const MK_CLK_HEAD = ['id', 'at', 'ref', 'via', 'service', 'gov', 'sex', 'pick', 'pickStaffId', 'out', 'status', 'caseId', 'by', 'doneAt'];
const MK_VIA = ['واتساب', 'اتصال'];
const MK_GOVS = ['عمان', 'الزرقاء', 'إربد', 'البلقاء', 'مادبا', 'المفرق', 'جرش', 'عجلون', 'الكرك', 'الطفيلة', 'معان', 'العقبة'];
const MK_COVER = ['عمان', 'الزرقاء'];
const MK_CLK_HOUR = 60;
const MK_BUSY = ['شغّال', 'شغّالة', 'مؤكد'];
const MK_TYPES = ['مرافق', 'ممرض', 'زيارة', 'مش متأكد'];
const MK_SHIFTS = ['8', '12', '24', 'زيارة', ''];

function mkSheet_(name, head) {
  const ss = ss_(); let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange(1, 1, 1, head.length).setValues([head]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function mkRows_(name, head) {
  const v = mkSheet_(name, head).getDataRange().getDisplayValues(); const h = v.shift() || head;
  return v.map((r, i) => { const o = { _row: i + 2 }; h.forEach((k, j) => o[k] = r[j]); return o; }).filter(o => o[head[0]]);
}
function mkSet_(name, head, row, o) { mkSheet_(name, head).getRange(row, 1, 1, head.length).setNumberFormat('@').setValues([head.map(k => String(o[k] == null ? '' : o[k]))]); }
function mkClean_(s, n) { return String(s == null ? '' : s).replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n); }
function mkDigits_(p) { return String(p || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/\D/g, ''); }
function mkPhoneOk_(p) { const d = mkDigits_(p); return /^07[789]\d{7}$/.test(d) || /^9627[789]\d{7}$/.test(d) || /^009627[789]\d{7}$/.test(d); }
function mkKey_() { return Utilities.getUuid().replace(/-/g, '').slice(0, 16); }
function mkToday_() { return Utilities.formatDate(new Date(), 'Asia/Amman', 'yyyy-MM-dd'); }
function mkGov_(a) { return mkClean_(String(a || '').split(' - ')[0], 30); }
function mkType_(t) { t = String(t || ''); return /ممرض/.test(t) ? 'ممرض' : /مرافق/.test(t) ? 'مرافق' : ''; }

// شو بينعرض للناس (بدون أي إشي بيدل على الشخص)
function mkPublic_() {
  const t = mkToday_(), show = {};
  mkRows_(MK_SHOW, MK_SHOW_HEAD).forEach(r => { if (r.show === 'نعم') show[r.staffId] = r.key; });
  const busy = {};
  readAll_('Cases').forEach(c => { if (MK_BUSY.indexOf(c.status) >= 0 && c.staffId && (!c.endDate || c.endDate >= t)) busy[c.staffId] = c.endDate || '1'; });
  return readAll_('Staff')
    .filter(s => show[s.id] && s.active !== 'لا' && mkType_(s.type))
    .map(s => ({ key: show[s.id], first: mkClean_(String(s.name || '').split(/\s+/)[0], 20), type: mkType_(s.type), fem: /ة$/.test(String(s.type || '').trim()) || /ممرضة|مرافقة/.test(s.type || ''), specialty: mkClean_(s.specialty, 40), gov: mkGov_(s.area), rating: (+s.rating > 0 && +s.rating <= 5) ? Math.round(+s.rating * 10) / 10 : null, free: !busy[s.id], freeFrom: busy[s.id] && busy[s.id] !== '1' ? busy[s.id] : '' }))
    .sort((a, b) => (b.free - a.free) || ((b.rating || 0) - (a.rating || 0)));
}

// 🌐 عامة (بدون دخول)
function marketList() {
  try {
    const cache = CacheService.getScriptCache(), hit = cache.get('MK_LIST');
    if (hit) return { ok: true, data: JSON.parse(hit) };
    const d = mkPublic_(); cache.put('MK_LIST', JSON.stringify(d), 120);
    return { ok: true, data: d };
  } catch (e) { return { ok: false, error: 'صار خلل، جرّب بعد شوي' }; }
}

// 🌐 عامة (بدون دخول): الطلب بيوصل للمكتب بس
function marketRequest(p) {
  p = p || {};
  if (p.website) return { ok: true, data: { done: true } };           // فخ الروبوتات: بنرد عادي وما بنحفظ
  const name = mkClean_(p.name, 60), phone = mkDigits_(p.phone), area = mkClean_(p.area, 80), note = mkClean_(p.note, 300);
  const service = MK_TYPES.indexOf(p.service) >= 0 ? p.service : '', shift = MK_SHIFTS.indexOf(String(p.shift || '')) >= 0 ? String(p.shift || '') : '';
  const sd = /^\d{4}-\d{2}-\d{2}$/.test(p.startDate || '') ? p.startDate : '';
  if (name.length < 2) return { ok: false, error: 'اكتب الاسم' };
  if (!mkPhoneOk_(phone)) return { ok: false, error: 'رقم الموبايل لازم يكون 10 أرقام ويبلّش بـ 077 أو 078 أو 079' };
  if (!area) return { ok: false, error: 'اكتب المنطقة' };
  if (!service) return { ok: false, error: 'اختار نوع الخدمة' };
  const cache = CacheService.getScriptCache(), kp = 'MK_P_' + phone.slice(-9), kg = 'MK_G_' + Utilities.formatDate(new Date(), 'Asia/Amman', 'yyyyMMddHH');
  if (+(cache.get(kp) || 0) >= 3) return { ok: false, error: 'وصلنا طلبك، رح نحكيك قريب 🤍' };
  if (+(cache.get(kg) || 0) >= 40) return { ok: false, error: 'في ضغط هلأ، جرّب بعد شوي أو احكينا واتساب' };
  let pick = '', pickStaffId = '';
  if (p.key && /^[a-f0-9]{16}$/.test(p.key)) {
    const r = mkRows_(MK_SHOW, MK_SHOW_HEAD).find(x => x.key === p.key && x.show === 'نعم');
    if (r) { pickStaffId = r.staffId; const s = readAll_('Staff').find(x => x.id === r.staffId); pick = s ? mkClean_(String(s.name || '').split(/\s+/)[0], 20) + ' (' + mkType_(s.type) + ')' : ''; }
  }
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const id = 'R' + Utilities.formatDate(new Date(), 'Asia/Amman', 'yyMMddHHmmss') + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
    appendText_(mkSheet_(MK_REQ, MK_REQ_HEAD), [id, now_(), name, phone, area, service, shift, sd, pick, pickStaffId, note, 'جديد', '', '', '']);
    cache.put(kp, String(+(cache.get(kp) || 0) + 1), 21600); cache.put(kg, String(+(cache.get(kg) || 0) + 1), 3700);
    log_('الموقع', 'طلب جديد من صفحة اطلب ممرض', 'MarketRequests', id);
    return { ok: true, data: { done: true } };
  } finally { lock.releaseLock(); }
}

// 🌐 عامة (بدون دخول): كبسة واتساب أو اتصال. أي اسم أو رقم بينبعت بينتجاهل، وكل خانة من قائمة معروفة
function marketClick(p) {
  p = p || {};
  if (p.website) return { ok: true, data: { done: true } };           // فخ الروبوتات
  const pickOf = (list, v) => { const x = mkClean_(v, 30); return list.indexOf(x) >= 0 ? x : ''; };
  const ref = /^T-\d{4}$/.test(String(p.ref || '')) ? String(p.ref) : '', via = pickOf(MK_VIA, p.via);
  if (!ref || !via) return { ok: false, error: 'طلب ناقص' };
  let service = pickOf(MK_TYPES, p.service);
  const gov = pickOf(MK_GOVS, p.gov), sex = p.sex === 'f' ? 'ست' : p.sex === 'm' ? 'رجل' : '';
  const cache = CacheService.getScriptCache(), kr = 'MK_CR_' + ref + (via === 'اتصال' ? 'T' : 'W'), kg = 'MK_CG_' + Utilities.formatDate(new Date(), 'Asia/Amman', 'yyyyMMddHH');
  if (cache.get(kr)) return { ok: true, data: { done: true } };       // نفس الكبسة مرتين
  if (+(cache.get(kg) || 0) >= MK_CLK_HOUR) return { ok: false, error: 'في ضغط هلأ' };
  const lock = LockService.getScriptLock();
  try { lock.waitLock(20000); } catch (e) { return { ok: false, error: 'في ضغط هلأ' }; }
  try {
    let pick = '', pickStaffId = '';
    if (/^[a-f0-9]{16}$/.test(String(p.key || ''))) {
      const r = mkRows_(MK_SHOW, MK_SHOW_HEAD).find(x => x.key === p.key && x.show === 'نعم'), s = r && readAll_('Staff').find(x => x.id === r.staffId);
      if (s) { pickStaffId = r.staffId; pick = mkClean_(String(s.name || '').split(/\s+/)[0], 20) + ' (' + mkType_(s.type) + ')'; service = service || mkType_(s.type); }
    }
    const id = 'K' + Utilities.formatDate(new Date(), 'Asia/Amman', 'yyMMddHHmmss') + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
    appendText_(mkSheet_(MK_CLK, MK_CLK_HEAD), [id, now_(), ref, via, service, gov, sex, pick, pickStaffId, gov && MK_COVER.indexOf(gov) < 0 ? 'برّا التغطية' : '', 'جديد', '', '', '']);
    cache.put(kr, '1', 21600); cache.put(kg, String(+(cache.get(kg) || 0) + 1), 3700);
    return { ok: true, data: { done: true } };
  } catch (e) { return { ok: false, error: 'صار خلل' }; } finally { lock.releaseLock(); }
}

// عمّان / الزرقاء / برّا / مش محدد. النموذج فيه منطقة مكتوبة بالإيد، فبنقارن بدون همزات وتشكيل
function mkZone_(area) {
  const nrm = x => String(x || '').replace(/[\u064B-\u0652]/g, '').replace(/[أإآ]/g, 'ا').replace(/ء/g, '').trim(), a = nrm(area);
  const g = MK_GOVS.find(x => a.indexOf(nrm(x)) === 0);
  return !g ? 'none' : g === 'عمان' ? 'amman' : g === 'الزرقاء' ? 'zarqa' : 'out';
}
// كم طلب بآخر 7 أيام (واتساب واتصال ونموذج). نفس رقم الطلب بينحسب مرة، والمشيول ما بينحسب
function mkWeek_(clicks, reqs) {
  const d = mkToday_().split('-').map(Number), from = new Date(Date.UTC(d[0], d[1] - 1, d[2] - 6)).toISOString().slice(0, 10);
  const w = { amman: 0, zarqa: 0, out: 0, none: 0 }, seen = {}, live = r => r.status !== 'انلغى' && String(r.at).slice(0, 10) >= from;
  clicks.filter(live).forEach(c => { if (!seen[c.ref]) { seen[c.ref] = 1; w[mkZone_(c.gov)]++; } });
  reqs.filter(live).forEach(r => w[mkZone_(r.area)]++);
  return w;
}

// 🔒 للمكتب: get (مين ظاهر + الطلبات والكبسات) / show (staffId, on) / done (id, caseId) / drop (id)
function marketAdmin(token, action, p) {
  let user; try { user = auth_(token); } catch (e) { return { ok: false, auth: true, error: 'ادخل من جديد' }; }
  p = p || {};
  try {
    if (action === 'get') {
      const show = {}; mkRows_(MK_SHOW, MK_SHOW_HEAD).forEach(r => show[r.staffId] = r.show === 'نعم');
      const reqs = mkRows_(MK_REQ, MK_REQ_HEAD).map(r => { const o = {}; MK_REQ_HEAD.forEach(k => o[k] = r[k]); return o; }).reverse();
      const clicks = mkRows_(MK_CLK, MK_CLK_HEAD).map(r => { const o = {}; MK_CLK_HEAD.forEach(k => o[k] = r[k]); return o; }).reverse();
      return { ok: true, data: { show, requests: reqs, clicks: clicks.filter(c => c.status === 'جديد'), week: mkWeek_(clicks, reqs) } };
    }
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      if (action === 'show') {
        const sid = String(p.staffId || ''); if (!readAll_('Staff').some(s => s.id === sid)) return { ok: false, error: 'مش موجود بالطاقم' };
        const rows = mkRows_(MK_SHOW, MK_SHOW_HEAD), r = rows.find(x => x.staffId === sid), on = p.on ? 'نعم' : 'لا';
        const o = { staffId: sid, key: r ? r.key : mkKey_(), show: on, by: user.username, at: now_() };
        if (r) mkSet_(MK_SHOW, MK_SHOW_HEAD, r._row, o); else appendText_(mkSheet_(MK_SHOW, MK_SHOW_HEAD), MK_SHOW_HEAD.map(k => o[k]));
        CacheService.getScriptCache().remove('MK_LIST');
        log_(user.username, on === 'نعم' ? 'ظاهر بصفحة اطلب ممرض' : 'مخفي من صفحة اطلب ممرض', 'Staff', sid);
        return { ok: true, data: { on: on === 'نعم' } };
      }
      if (action === 'done' || action === 'drop') {
        const clk = String(p.id || '').charAt(0) === 'K', sh = clk ? MK_CLK : MK_REQ, head = clk ? MK_CLK_HEAD : MK_REQ_HEAD;   // K = كبسة، R = نموذج
        const r = mkRows_(sh, head).find(x => x.id === String(p.id || '')); if (!r) return { ok: false, error: 'الطلب مش موجود' };
        r.status = action === 'done' ? 'صار حالة' : 'انلغى'; r.caseId = mkClean_(p.caseId, 20); r.by = user.username; r.doneAt = now_();
        mkSet_(sh, head, r._row, r);
        log_(user.username, 'طلب الموقع: ' + r.status, sh, r.id);
        return { ok: true };
      }
    } finally { lock.releaseLock(); }
    return { ok: false, error: 'أمر مش معروف' };
  } catch (e) { return { ok: false, error: String(e.message || e) }; }
}
