/* ======================= قراءة سريعة (29/12/2026) ======================= */
// كل جدول كان بينقرأ بطلب لحاله (~0.3 ثانية). هون بنجيب كل الجداول اللي بتحتاجها الشاشة بطلب واحد (Sheets API).
// بس للقراءة (get/list). إذا صار أي خلل، VALS_ بتضل null والنظام بيرجع يقرأ بالطريقة القديمة لحاله.
var VALS_ = null;
const FAST_ALL = ['Cases', 'Installments', 'Payments', 'Staff', 'Payouts', 'Leaves', 'Replacements', 'Complaints', 'Calls'];
const FAST_READS = {
  getBoot: ['Users', 'Settings'],
  getDashboard: ['Users', 'Settings', '@family', '@nurse'].concat(FAST_ALL),
  listCases: ['Users'].concat(FAST_ALL),
  getCase: ['Users', 'Settings', '@family', '@nurse', 'Log'].concat(FAST_ALL),
  listStaff: ['Users', 'Staff', 'Cases'],
  getStaff: ['Users', 'Staff', 'Cases', 'Payouts', 'Replacements']
};
// أسماء ورقتين الفورمات من DEFAULT_SETTINGS. إذا اسم مش موجود بالشيت، الطلب بيفشل وبنرجع للطريقة القديمة
function fastNames_(action) {
  return (FAST_READS[action] || []).map(n => n === '@family' ? DEFAULT_SETTINGS.familySheet : n === '@nurse' ? DEFAULT_SETTINGS.nurseSheet : n).filter(Boolean);
}
function fastLoad_(names) {
  VALS_ = null;
  if (!names.length) return false;
  try {
    const r = Sheets.Spreadsheets.Values.batchGet(props_().getProperty('SS_ID'), { ranges: names.map(n => "'" + String(n).replace(/'/g, "''") + "'"), valueRenderOption: 'FORMATTED_VALUE' }).valueRanges;
    const o = {}; names.forEach((n, i) => o[n] = fastPad_(r[i].values || [])); VALS_ = o; return true;
  } catch (e) { return false; }
}
// الـAPI بيقص الخانات الفاضية من آخر السطر. بنرجّعها فاضية عشان تطلع زي getDisplayValues
function fastPad_(v) {
  const w = v.reduce((a, r) => Math.max(a, r.length), 0);
  return v.map(r => { const x = r.map(c => String(c)); while (x.length < w) x.push(''); return x; });
}
// نسخة جديدة كل مرة، لأنه القارئ بيعمل shift على العناوين
function fastRows_(name) { return VALS_ && VALS_[name] ? VALS_[name].map(r => r.slice()) : null; }

// ⚙️ من المحرر (Run): قياس ومقارنة. قراءة بس، وما بتطبع ولا معلومة من الجداول
function speedTest() {
  const names = fastNames_('getCase'), T = f => { const t = Date.now(); f(); return Date.now() - t; };
  const old = {}, a = [], b = []; let ok = true;
  for (let i = 0; i < 3; i++) {
    a.push(T(() => names.forEach(n => old[n] = sh_(n).getDataRange().getDisplayValues())));
    b.push(T(() => { ok = fastLoad_(names) && ok; }));
  }
  console.log('القديم (ms): ' + a.join(', ') + ' | الجديد (ms): ' + b.join(', ') + ' | جداول: ' + names.length + ' | نجح: ' + ok);
  if (!ok) { try { Sheets.Spreadsheets.Values.batchGet(props_().getProperty('SS_ID'), { ranges: names }); } catch (e) { console.log('السبب: ' + String(e.message).slice(0, 200)); } return; }
  names.forEach(n => {
    const x = old[n], y = fastRows_(n), diff = [];
    // السطور والأعمدة الفاضية بالآخر ما بتفرق
    for (let i = 0; i < Math.max(x.length, y.length); i++) for (let j = 0; j < Math.max((x[0] || []).length, (y[0] || []).length); j++)
      if (String((x[i] || [])[j] || '') !== String((y[i] || [])[j] || '')) diff.push(i + ':' + j);
    console.log((diff.length ? '❌ ' : '✅ ') + n + ' سطور ' + x.length + '/' + y.length + ' أعمدة ' + (x[0] || []).length + '/' + (y[0] || []).length + (diff.length ? ' فروقات ' + diff.length + ' أولها ' + diff.slice(0, 3).join(' ') : ''));
  });
}
