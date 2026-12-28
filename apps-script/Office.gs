/* ======================= أدوات المكتب (طلب ياسين 28/12/2026) ======================= */
// 1) missing: الحالات الشغّالة اللي ما وصل تقريرها اليوم (للتنبيه بالرئيسية).
// 2) sentList / sentSet: علامة «انبعت للأهل» بالشيت، عشان ياسين ومهند الاثنين يشوفوها.
//    بتنحفظ بورقة SentMarks: رقم الحالة + مفتاح التقرير بس، بدون أي نص من التقرير.
// 3) backupInfo / backupNow + backupSetup: نسخة من الشيت كل جمعة الساعة 3 الفجر لمجلد خاص بدرايف ياسين،
//    وبتضل آخر 8 نسخ. النسخة ما بتنشارك مع حدا.

const OF_ACTIVE = ['شغّال', 'شغّالة', 'مؤكد'];
const OF_SENT = 'SentMarks';
const OF_SENT_HEAD = ['caseId', 'key', 'by', 'at'];
const OF_BK_FOLDER = 'بلسم الشفاء — نسخ احتياطية للشيت';
const OF_BK_KEEP = 8;

function ofSheet_(name, head) {
  const ss = ss_(); let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange(1, 1, 1, head.length).setValues([head]).setFontWeight('bold');
    sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).setNumberFormat('@');
    sh.setFrozenRows(1);
  }
  return sh;
}
function ofRepDate_(r) { return parseFormDate_(r['تاريخ التقرير']) || parseFormDate_(r['Timestamp'] || r['طابع زمني']); }

function ofMissing_() {
  const t = today_(), st = settings_();
  const have = {};
  formRows_(st.nurseSheet).forEach(r => { if (ofRepDate_(r) === t) have[String(r['رقم الحالة'] || '').trim()] = 1; });
  return readAll_('Cases')
    .filter(c => OF_ACTIVE.indexOf(c.status) >= 0 && c.serviceType !== 'visit' && (!c.startDate || c.startDate <= t) && (!c.endDate || c.endDate >= t) && !have[c.id])
    .map(c => ({ id: c.id, ptName: c.ptName, staffId: c.staffId, startDate: c.startDate, endDate: c.endDate, pkgLabel: c.pkgLabel, notes: c.notes }));
}

function ofBkFolder_() {
  const it = DriveApp.getFoldersByName(OF_BK_FOLDER);
  return it.hasNext() ? it.next() : DriveApp.createFolder(OF_BK_FOLDER);
}
function ofBkList_() {
  const out = [], it = ofBkFolder_().getFiles();
  while (it.hasNext()) { const f = it.next(); out.push({ f, at: f.getDateCreated().getTime() }); }
  return out.sort((a, b) => b.at - a.at);
}
function ofBackup_() {
  const name = 'نسخة الشيت ' + Utilities.formatDate(new Date(), 'Asia/Amman', 'yyyy-MM-dd HH:mm');
  DriveApp.getFileById(ss_().getId()).makeCopy(name, ofBkFolder_());
  ofBkList_().slice(OF_BK_KEEP).forEach(x => x.f.setTrashed(true));
  return name;
}
function ofBkInfo_() {
  const l = ofBkList_(), on = ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'backupWeekly');
  return { on, count: l.length, last: l.length ? Utilities.formatDate(new Date(l[0].at), 'Asia/Amman', 'yyyy-MM-dd HH:mm') : '' };
}
// بيشتغل لحاله كل جمعة
function backupWeekly() { try { ofBackup_(); } catch (e) { log_('system', 'نسخة احتياطية فشلت', 'Backup', String(e.message || e)); } }
// ⚙️ مرة وحدة من المحرر (Run): بيشغّل النسخة الأسبوعية وبيعمل أول نسخة
function backupSetup() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'backupWeekly').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('backupWeekly').timeBased().onWeekDay(ScriptApp.WeekDay.FRIDAY).atHour(3).inTimezone('Asia/Amman').create();
  return ofBackup_();
}

/* ---- من النظام (ياسين ومهند بس) ---- */
function officeAdmin(token, action, p) {
  try {
    const user = auth_(token); p = p || {};
    if (action === 'missing') return { ok: true, data: { today: today_(), cases: ofMissing_() } };
    if (action === 'sentList') {
      const id = String(p.caseId || '');
      const v = ofSheet_(OF_SENT, OF_SENT_HEAD).getDataRange().getDisplayValues(); v.shift();
      return { ok: true, data: v.filter(r => r[0] === id).map(r => r[1]) };
    }
    if (action === 'backupInfo') return { ok: true, data: ofBkInfo_() };
    if (action !== 'sentSet' && action !== 'backupNow') throw new Error('أمر غير معروف');
    const lock = LockService.getScriptLock(); lock.waitLock(20000);
    try {
      if (action === 'backupNow') { const n = ofBackup_(); log_(user.username, 'نسخة احتياطية', 'Backup', n); return { ok: true, data: ofBkInfo_() }; }
      const id = String(p.caseId || ''), key = String(p.key || '');
      if (!/^[A-Za-z0-9\-_]{1,30}$/.test(id) || !/^[0-9]{1,7}$|^\d{4}-\d{2}-\d{2}$/.test(key)) throw new Error('تقرير غير معروف');
      if (!readAll_('Cases').some(c => c.id === id)) throw new Error('الحالة مش موجودة');
      const sh = ofSheet_(OF_SENT, OF_SENT_HEAD), v = sh.getDataRange().getDisplayValues();
      if (!v.some(r => r[0] === id && r[1] === key)) appendText_(sh, [id, key, user.username, now_()]);
      return { ok: true, data: true };
    } finally { lock.releaseLock(); }
  } catch (e) {
    if (String(e.message) === 'AUTH') return { ok: false, auth: true, error: 'انتهت الجلسة، ادخل من جديد' };
    return { ok: false, error: String(e.message || e) };
  }
}
