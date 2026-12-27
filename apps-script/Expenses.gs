/* ======================= مصاريف المكتب (طلب ياسين 27/12/2026) ======================= */
// مصاريف عامة للمكتب مش لحالة معيّنة: دعاية وإعلان، نقل ومواصلات، وغيرها.
// بتنحفظ بورقة جديدة Expenses بنفس الشيت. ما بتغيّر أي حساب قديم بالحالات؛
// الشاشة بتعرض «صافي الشهر» = ربح حالات الشهر − مصاريف الشهر.
// الحذف بيعلّم السطر «محذوف» وما بيمسحه من الشيت.

const EXP_SHEET = 'Expenses';
const EXP_HEAD = ['id', 'date', 'category', 'amount', 'note', 'by', 'createdAt', 'deleted'];

function expSheet_() {
  const ss = ss_(); let sh = ss.getSheetByName(EXP_SHEET);
  if (!sh) {
    sh = ss.insertSheet(EXP_SHEET);
    sh.getRange(1, 1, 1, EXP_HEAD.length).setValues([EXP_HEAD]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function expRows_() {
  const v = expSheet_().getDataRange().getDisplayValues(); v.shift();
  return v.map((r, i) => ({ row: i + 2, id: r[0], date: r[1], category: r[2], amount: Number(r[3]) || 0, note: r[4], by: r[5], deleted: r[7] === 'نعم' }))
    .filter(x => x.id);
}
const expClean_ = (s, max) => String(s == null ? '' : s).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, max);

/* ---- من النظام (ياسين ومهند بس) ---- */
function expAdmin(token, action, p) {
  try {
    const user = auth_(token); p = p || {};
    if (action === 'list') {
      const m = String(p.month || ''); if (!/^\d{4}-\d{2}$/.test(m)) throw new Error('الشهر مش واضح');
      const items = expRows_().filter(x => !x.deleted && x.date.slice(0, 7) === m)
        .sort((a, b) => a.date < b.date ? 1 : a.date > b.date ? -1 : 0)
        .map(x => ({ id: x.id, date: x.date, category: x.category, amount: x.amount, note: x.note, by: x.by }));
      const total = Math.round(items.reduce((a, x) => a + x.amount, 0) * 100) / 100;
      return { ok: true, data: { month: m, items, total } };
    }
    if (action !== 'add' && action !== 'del') throw new Error('أمر غير معروف');
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      const sh = expSheet_();
      if (action === 'add') {
        const date = String(p.date || ''), amount = Math.round(Number(p.amount) * 100) / 100;
        const category = expClean_(p.category, 40), note = expClean_(p.note, 200);
        if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new Error('التاريخ مش واضح');
        if (!(amount > 0) || amount > 100000) throw new Error('اكتب المبلغ صح');
        if (!category) throw new Error('اختار نوع المصروف');
        const id = 'E' + Date.now().toString(36) + Math.floor(Math.random() * 1296).toString(36);
        appendText_(sh, [id, date, category, String(amount), note, user.username, now_(), '']);
        log_(user.username, 'مصروف', 'Expenses', id + ' ' + category + ' ' + amount);
        return { ok: true, data: { id } };
      }
      const id = String(p.id || ''); if (!/^E[a-z0-9]+$/.test(id)) throw new Error('مصروف غير معروف');
      const r = expRows_().find(x => x.id === id && !x.deleted); if (!r) throw new Error('المصروف مش موجود');
      sh.getRange(r.row, 8, 1, 1).setValues([['نعم']]);
      log_(user.username, 'حذف مصروف', 'Expenses', id + ' ' + r.category + ' ' + r.amount);
      return { ok: true, data: true };
    } finally { lock.releaseLock(); }
  } catch (e) {
    if (String(e.message) === 'AUTH') return { ok: false, auth: true, error: 'انتهت الجلسة، ادخل من جديد' };
    return { ok: false, error: String(e.message || e) };
  }
}
