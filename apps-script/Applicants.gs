/* ======================= المتقدمين (من فورم التوظيف) ======================= */
// النظام بيقرأ شيت فورم التوظيف مباشرة (قراءة بس، ما بيكتب عليه ولا بيمسح منه)،
// وبيعرض المتقدمين لياسين ومهند عشان يختاروا منهم لما تجي حالة.
// «مش مناسب» بينحفظ بورقة جديدة ApplicantsHidden بهاد الشيت (المفتاح بس، مش بيانات المتقدم).
// الإضافة للطاقم بتصير من الشاشة بـ saveStaff الموجودة، مش من هون.

const APP_HIDE_SHEET = 'ApplicantsHidden';
const APP_HIDE_HEAD = ['key', 'hidden', 'by', 'at'];

/* ⚙️ مصدر المتقدمين: لازم يرجّع نفس الصفوف اللي بيقرأها importStaff (مصفوفة objects مفاتيحها عناوين الأعمدة).
   إذا importStaff بيقرأ الشيت بطريقة ثانية، عدّل هالدالة بس عشان تقرأ نفس الشيت. */
function appSourceRows_() {
  const st = settings_();
  const ref = st.staffSheet || st.jobSheet || st.hiringSheet || st.applySheet || st.staffFormSheet || props_().getProperty('APPLICANT_SHEET');
  if (!ref) throw new Error('ما لقينا شيت فورم التوظيف');
  return formRows_(ref);
}

const APP_COLS = {
  name: [/^(ال)?اسم( ال(كامل|رباعي|ثلاثي))?$/, /اسم(?!.*(المستخدم|المريض|الأب|الام|الأم|العائلة))/, /name/i],
  phone: [/واتس|whats/i, /موبايل|جوال|هاتف|تلفون|phone|mobile/i, /^رقم( ال)?(تواصل|الاتصال)/],
  type: [/الوظيفة|المسمى|نوع (العمل|الوظيفة|الخدمة)|التخصص المطلوب|بتقدم|متقدم ل|position|job/i, /تخصص|مهنة|ممرض|مرافق/],
  area: [/منطقة|المنطقه|السكن|مكان الإقامة|مكان الاقامة|العنوان|المدينة|المحافظة|area|city/i],
  exp: [/خبر|سنوات|experience/i],
  gender: [/الجنس|gender/i],
  date: [/^timestamp$|طابع زمني|التاريخ والوقت/i]
};
const APP_SECRET = /هوية|وطني|جواز|كلمة|باسورد|password|صورة|ملف|رفع|upload|drive\.google|iban|حساب بنك/i;

function appCols_(head) {
  const used = {}, out = {};
  Object.keys(APP_COLS).forEach(k => {
    for (const re of APP_COLS[k]) {
      const h = head.find(x => !used[x] && re.test(String(x).trim()) && !(k !== 'date' && APP_SECRET.test(x)) && !(k === 'phone' && /هوية|وطني|مزاولة|ترخيص/.test(x)));
      if (h) { out[k] = h; used[h] = 1; break; }
    }
  });
  return out;
}
function appDigits_(p) {
  return String(p || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/\D/g, '').replace(/^00/, '').replace(/^962/, '').replace(/^0/, '');
}
function appType_(v) { v = String(v || ''); return /مراف/.test(v) ? 'مرافق' : /ممرض|تمريض|nurse/i.test(v) ? 'ممرض' : ''; }
function appDate_(v) {
  v = String(v || '').trim(); let m = v.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/); if (m) return m[1] + '-' + ('0' + m[2]).slice(-2) + '-' + ('0' + m[3]).slice(-2);
  m = v.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})/); if (m) return m[3] + '-' + ('0' + m[2]).slice(-2) + '-' + ('0' + m[1]).slice(-2);
  return '';
}
function appHideSheet_() {
  const ss = ss_(); let sh = ss.getSheetByName(APP_HIDE_SHEET);
  if (!sh) {
    sh = ss.insertSheet(APP_HIDE_SHEET);
    sh.getRange(1, 1, 1, APP_HIDE_HEAD.length).setValues([APP_HIDE_HEAD]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function appHidden_() {
  const v = appHideSheet_().getDataRange().getDisplayValues(); v.shift();
  const o = {}; v.forEach((r, i) => { if (r[0]) o[r[0]] = { row: i + 2, hidden: r[1] === 'نعم' }; }); return o;
}

function appList_() {
  const rows = appSourceRows_();
  if (!rows.length) return { cols: {}, items: [] };
  const head = Object.keys(rows[0]).filter(k => k.charAt(0) !== '_');
  const C = appCols_(head);
  const hid = appHidden_();
  const staffPh = {}; readAll_('Staff').forEach(s => { const d = appDigits_(s.phone); if (d) staffPh[d] = s.id; });
  const byKey = {};
  rows.forEach((r, i) => {
    const name = String(r[C.name] || '').trim(), phone = String(r[C.phone] || '').trim();
    if (!name && !phone) return;
    const d = appDigits_(phone), key = d ? 'P' + d : 'R' + (r._row || i + 2);
    const extra = head.filter(h => h !== C.date && !APP_SECRET.test(h) && String(r[h] || '').trim() !== '').map(h => [h, String(r[h])]);
    byKey[key] = {    // نفس الشخص سجّل أكثر من مرة: بيضل آخر تسجيل
      key, name, phone, type: appType_(r[C.type]) || appType_(extra.map(x => x[1]).join(' ')), typeRaw: String(r[C.type] || ''),
      area: String(r[C.area] || ''), exp: String(r[C.exp] || ''), gender: String(r[C.gender] || ''),
      date: appDate_(r[C.date]), staffId: d && staffPh[d] || '', hidden: !!(hid[key] && hid[key].hidden), extra
    };
  });
  const items = Object.keys(byKey).map(k => byKey[k]);
  items.sort((a, b) => a.date < b.date ? 1 : a.date > b.date ? -1 : 0);
  return { cols: C, items };
}

/* ---- من النظام (ياسين ومهند بس) ---- */
function appAdmin(token, action, p) {
  try {
    const user = auth_(token); p = p || {};
    if (action === 'list') return { ok: true, data: appList_() };
    if (action !== 'hide' && action !== 'unhide') throw new Error('أمر غير معروف');
    const key = String(p.key || ''); if (!/^[PR]\d+$/.test(key)) throw new Error('متقدم غير معروف');
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const sh = appHideSheet_(), h = appHidden_()[key];
      const vals = [key, action === 'hide' ? 'نعم' : 'لا', user.username, now_()];
      if (h) sh.getRange(h.row, 1, 1, vals.length).setValues([vals]); else appendText_(sh, vals);
      log_(user.username, action === 'hide' ? 'متقدم مش مناسب' : 'رجّع متقدم', 'Applicants', key);
      return { ok: true, data: true };
    } finally { lock.releaseLock(); }
  } catch (e) {
    if (String(e.message) === 'AUTH') return { ok: false, auth: true, error: 'انتهت الجلسة، ادخل من جديد' };
    return { ok: false, error: String(e.message || e) };
  }
}
