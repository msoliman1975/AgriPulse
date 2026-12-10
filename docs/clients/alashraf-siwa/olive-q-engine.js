// Questionnaire engine: renders sections, saves answers in this browser, tracks progress, builds a copyable summary.
{
document.documentElement.setAttribute('dir', 'rtl'); document.documentElement.setAttribute('lang', 'ar');
const P = {1: 'أساسي', 2: 'مهم', 3: 'إضافي'};
const {S, STG, YSTG} = window.OQ;

// plan for bearing trees, stage by stage
const PLANQ = [
 {k:'sub', t:'الخطة السنوية'},
 {k:'r', t:'هل توجد خطة زراعية سنوية مكتوبة؟', o:['نعم، مفصّلة بالأطوار','نعم، عامة','لا، حسب الخبرة'], p:1, h:'تُحوَّل خطة المزرعة إلى مهام وتنبيهات في AgriPulse حسب الطور.'},
 {k:'t', t:'من يُعد الخطة، ومتى تُراجَع؟', p:1},
 {k:'r', t:'هل الخطة واحدة لكل القطع والأصناف أم تختلف؟', o:['واحدة','تختلف حسب الصنف','تختلف حسب عمر الأشجار','تختلف حسب القطعة'], p:1},
 {k:'tb', t:'العمالة حسب الطور', p:2, cols:['الطور','عدد العمال','عدد أيام العمل','العمليات الرئيسية'], rows:0, pre:STG.map(s => [s.n])},
];
STG.forEach(s => {
  PLANQ.push({k:'sub', t:`${s.n} · ${s.d}`});
  PLANQ.push({k:'tb', t:`العمليات المنفّذة في طور ${s.n}`, p:1, cols:['العملية','منفّذة؟ (نعم / لا)','التوقيت الفعلي','العدد / الكمية','المسؤول','ملاحظات'], rows:1, pre:s.ops.map(o => [o]), h:'نسجّل كل عملية بتاريخها حتى لا تُقرأ تغيّرات صور الأقمار الصناعية الناتجة عنها كمشكلة في الأشجار.'});
  PLANQ.push({k:'t', t:`الري في طور ${s.n}: عدد الريات في الأسبوع، ومدة الرية، ولتر لكل شجرة`, p:1});
  PLANQ.push({k:'t', t:`التسميد في طور ${s.n}: المادة والكمية لكل شجرة`, p:2});
  PLANQ.push({k:'t', t:`الآفات والأمراض التي تُراقب أو تُكافح في طور ${s.n}`, p:2});
  PLANQ.push({k:'a', t:`المخاطر والمشكلات المعتادة في طور ${s.n} (مثل: ${s.risk})، وكيف تتعاملون معها`, p:2});
  PLANQ.push({k:'t', t:`ما الذي يحدد بداية طور ${s.n} ونهايته في المزرعة؟ (علامة على الشجرة، تاريخ ثابت، قرار المهندس)`, p:3});
});
// plan for new plantings
const YQ = [
 {k:'sub', t:'الخطة العامة للزراعة الجديدة'},
 {k:'tb', t:'القطع المزروعة حديثًا', p:1, cols:['رمز القطعة','الصنف','عدد الشتلات','تاريخ الزراعة','المصدر (عقل / تطعيم)','عمر الشتلة عند الزراعة','ملاحظات'], rows:3, h:'AgriPulse يتبع خطة الشتلات حتى بداية الإثمار (نحو 4 سنوات للأشجار من العقل)، ثم ينقلها إلى خطة الأشجار المثمرة.'},
 {k:'c', t:'مواسم زراعة الشتلات في المزرعة', o:['منتصف فبراير – مايو','منتصف أغسطس – منتصف نوفمبر','حسب التوفر'], p:1},
 {k:'tb', t:'مواصفات الحفرة والزراعة', p:2, cols:['البند','القيمة / الطريقة'], rows:0, pre:[['أبعاد الحفرة (سم)'],['الكمبوست في الحفرة (كجم)'],['محسنات أخرى (جبس، كبريت، صخر فوسفات)'],['عدد النقاطات للشتلة وتصرفها'],['طريقة التثبيت والحماية']]},
 {k:'tb', t:'ري الأشجار الصغيرة حسب العمر (لتر/شجرة/يوم)', p:1, cols:['العمر','الشتاء','الربيع','الصيف','الخريف'], rows:0, pre:[['السنة الأولى'],['السنة الثانية'],['السنة الثالثة'],['السنة الرابعة']], h:'دليل هايفا يعطي للسنة الأولى 5–10 لتر/يوم وللرابعة 30–60 لتر/يوم حسب الموسم؛ نقارن به ما يُطبق.'},
 {k:'t', t:'متى يُسمح للأشجار الصغيرة بالإثمار لأول مرة؟', p:1},
 {k:'n', t:'نسبة نجاح الشتلات المزروعة في آخر موسم', u:'%', p:1},
];
STG.forEach((s, i) => {
  const y = YSTG[i];
  YQ.push({k:'sub', t:`${s.n} · ${s.d}`});
  YQ.push({k:'tb', t:`عمليات الأشجار الصغيرة في فترة ${s.n}`, p:1, cols:['العملية','منفّذة؟ (نعم / لا)','التوقيت الفعلي','العدد / الكمية','المسؤول','ملاحظات'], rows:1, pre:y.ops.map(o => [o])});
  YQ.push({k:'t', t:`ري الأشجار الصغيرة في فترة ${s.n}: عدد الريات في الأسبوع، ولتر لكل شجرة`, p:1});
  YQ.push({k:'t', t:`تسميد الأشجار الصغيرة في فترة ${s.n}: المادة والكمية`, p:2});
  YQ.push({k:'a', t:`المخاطر المعتادة على الأشجار الصغيرة في فترة ${s.n}${y.risk !== '—' ? ` (مثل: ${y.risk})` : ''}، وكيف تتعاملون معها`, p:2});
});
const at = S.findIndex(s => s.id === 'poll');
S.splice(at, 0,
 {id:'plan', t:'خطة الأشجار المثمرة حسب الطور', d:'لكل طور من أطوار الزيتون: العمليات المنفذة فعلًا، والري، والتسميد، والآفات، والمخاطر.', note:'العمليات في كل جدول هي المعتادة لهذا الطور في دليل الزيتون العضوي؛ نعلّم المنفّذ منها ونكتب توقيته الفعلي، ونضيف أي عملية أخرى في الصف الفارغ.', q:PLANQ},
 {id:'plany', t:'خطة الزراعة الجديدة حتى بداية الإثمار', d:'للشتلات والأشجار الصغيرة قبل الإثمار، بفترات التقويم نفسها.', note:'الأشجار الصغيرة لا تمر بأطوار الثمار، لكن نستخدم فترات التقويم نفسها حتى تتطابق الخطتان في الجدول الزمني.', q:YQ});

const KEY = 'alashraf-olive-q-v2';
let A = {};
try { A = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { A = {}; }
if (window.claude?.hot?.data && Object.keys(window.claude.hot.data).length) A = window.claude.hot.data;
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(A)); } catch (e) {} };
window.claude?.hot?.snapshot?.(() => A);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

S.forEach((s, si) => { let k = 0; s.q.forEach((q, qi) => { q.id = `${s.id}-${qi + 1}`; if (q.k !== 'sub') q.n = `${si + 1}.${++k}`; }); s.qq = s.q.filter(q => q.k !== 'sub'); });
const ALLQ = S.flatMap(s => s.q);

function field(q) {
  const v = A[q.id];
  if (q.k === 't') return `<input type="text" id="${q.id}" data-q="${q.id}" value="${esc(v)}">`;
  if (q.k === 'a') return `<textarea id="${q.id}" data-q="${q.id}">${esc(v)}</textarea>`;
  if (q.k === 'd') return `<div class="inrow"><input type="date" id="${q.id}" data-q="${q.id}" value="${esc(v)}"></div>`;
  if (q.k === 'n') return `<div class="inrow"><input type="number" inputmode="decimal" id="${q.id}" data-q="${q.id}" value="${esc(v)}"><span class="unit">${q.u || ''}</span></div>`;
  if (q.k === 'r' || q.k === 'c') {
    const type = q.k === 'r' ? 'radio' : 'checkbox';
    const cur = q.k === 'r' ? [v?.v] : (v?.v || []);
    const opts = q.o.map((o, i) => `<label><input type="${type}" name="${q.id}" id="${q.id}-o${i}" data-q="${q.id}" value="${esc(o)}" ${cur.includes(o) ? 'checked' : ''}>${esc(o)}</label>`).join('');
    const oth = q.other || q.o.includes('أخرى') ? `<input class="other" type="text" id="${q.id}-x" data-q="${q.id}" placeholder="أخرى / تفاصيل" aria-label="أخرى / تفاصيل" value="${esc(v?.x)}">` : '';
    return `<div class="opts" role="group">${opts}</div>${oth}`;
  }
  if (q.k === 'tb') return table(q);
}
function table(q) {
  const pre = q.pre || [], saved = A[q.id] || [];
  const n = Math.max(pre.length + (q.rows || 0), saved.length);
  let body = '';
  for (let r = 0; r < n; r++) body += '<tr>' + q.cols.map((c, ci) => {
    const p = pre[r]?.[ci];
    if (p !== undefined) return `<td class="pre">${esc(p)}</td>`;
    return `<td><input type="text" id="${q.id}-r${r}c${ci}" data-q="${q.id}" data-r="${r}" data-c="${ci}" aria-label="${esc(c)}" value="${esc(saved[r]?.[ci])}"></td>`;
  }).join('') + '</tr>';
  return `<div class="scroll"><table><thead><tr>${q.cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody id="${q.id}-b">${body}</tbody></table></div><button class="btn addrow" type="button" data-add="${q.id}">+ إضافة صف</button>`;
}
const answered = q => {
  const v = A[q.id];
  if (v == null) return false;
  if (q.k === 'tb') return v.some(r => r && r.some(x => x && String(x).trim()));
  if (q.k === 'r' || q.k === 'c') return !!((Array.isArray(v.v) ? v.v.length : v.v) || (v.x && v.x.trim()));
  return String(v).trim() !== '';
};

const main = document.getElementById('main');
main.innerHTML = S.map((s, si) => `
<section class="sec" id="s-${s.id}" aria-labelledby="h-${s.id}">
  <div class="sechead"><span class="num">${si + 1}</span><h2 id="h-${s.id}">${s.t}</h2><span class="cnt" id="c-${s.id}"></span><p>${s.d}</p></div>
  ${s.note ? `<div class="note">${s.note}</div>` : ''}
  ${s.q.map(q => q.k === 'sub' ? `<h3 class="sub" id="h-${q.id}">${q.t}</h3>` : `<div class="q p${q.p}" id="w-${q.id}"><div class="qh"><span class="qn">${q.n}</span><label class="qt" for="${q.k === 'tb' || q.k === 'r' || q.k === 'c' ? '' : q.id}">${q.t}</label><span class="pri p${q.p}">${P[q.p]}</span></div>${q.h ? `<p class="why">${q.h}</p>` : ''}<div style="margin-top:8px">${field(q)}</div></div>`).join('')}
</section>`).join('') + `
<section class="sec summary" id="s-summary"><div class="sechead"><span class="num">✓</span><h2>ملخص الإجابات</h2><span class="cnt"></span><p>نص الإجابات كلها مرتبًا حسب الأقسام، لنسخه في محضر الاجتماع أو إرساله للفريق.</p></div>
<div class="q"><div class="tools" style="margin-bottom:8px"><button class="btn on" type="button" id="mk">تحديث الملخص</button><button class="btn" type="button" id="cp">نسخ النص</button><button class="btn" type="button" id="clr">مسح كل الإجابات</button><span class="msg" id="msg" role="status"></span></div>
<textarea id="sumtxt" readonly aria-label="ملخص الإجابات"></textarea></div></section>
<p class="foot">التوقيت المرجعي للأطوار والعمليات المعتادة في كل طور مأخوذة من دليل الزيتون العضوي ومرجع «المؤشرات وأطوار فينولوجيا الزيتون» في AgriPulse. الإجابات محفوظة في هذا المتصفح فقط؛ انسخ الملخص لحفظها أو مشاركتها.</p>`;

function refresh() {
  let tot = 0, totq = 0; const tiles = [], toc = [];
  S.forEach((s, si) => {
    const a = s.qq.filter(answered).length; tot += a; totq += s.qq.length;
    const pct = Math.round(a / s.qq.length * 100);
    document.getElementById('c-' + s.id).textContent = `${a} / ${s.qq.length}`;
    tiles.push(`<a class="tile" href="#s-${s.id}"><span>${si + 1}. ${s.t}<em>${a}/${s.qq.length}</em></span><div class="bar"><i style="width:${pct}%"></i></div></a>`);
    toc.push(`<li><a href="#s-${s.id}" class="${a === s.qq.length ? 'done' : ''}"><span>${s.t}</span><em>${a}/${s.qq.length}</em></a>${(s.id === 'plan' || s.id === 'plany') ? '<ol class="subtoc">' + s.q.filter(q => q.k === 'sub').map(q => `<li><a href="#h-${q.id}"><span>${q.t.split(' · ')[0]}</span></a></li>`).join('') + '</ol>' : ''}</li>`);
  });
  toc.push(`<li><a href="#s-summary"><span>ملخص الإجابات</span><em></em></a></li>`);
  document.getElementById('map').innerHTML = tiles.join('');
  document.getElementById('toc').innerHTML = toc.join('');
  document.getElementById('tot').textContent = tot;
  document.getElementById('totq').textContent = totq;
}
function readQ(id) {
  const q = ALLQ.find(x => x.id === id); if (!q) return;
  if (q.k === 'tb') {
    const rows = [];
    document.querySelectorAll(`[data-q="${id}"][data-r]`).forEach(el => { (rows[+el.dataset.r] ||= [])[+el.dataset.c] = el.value; });
    A[id] = rows;
  } else if (q.k === 'r' || q.k === 'c') {
    const sel = [...document.querySelectorAll(`input[name="${id}"]:checked`)].map(el => el.value);
    A[id] = {v: q.k === 'r' ? (sel[0] || '') : sel, x: document.getElementById(id + '-x')?.value || ''};
  } else A[id] = document.getElementById(id).value;
  save(); refresh();
}
main.addEventListener('input', e => { const id = e.target.dataset?.q; if (id) readQ(id); });
main.addEventListener('change', e => { const id = e.target.dataset?.q; if (id) readQ(id); });
main.addEventListener('click', e => {
  const add = e.target.closest('[data-add]'); if (!add) return;
  const id = add.dataset.add, q = ALLQ.find(x => x.id === id), tb = document.getElementById(id + '-b'), r = tb.rows.length;
  const tr = document.createElement('tr');
  tr.innerHTML = q.cols.map((c, ci) => `<td><input type="text" id="${id}-r${r}c${ci}" data-q="${id}" data-r="${r}" data-c="${ci}" aria-label="${esc(c)}"></td>`).join('');
  tb.appendChild(tr); tr.querySelector('input').focus();
});
function summary() {
  const out = ['استبيان التحليل الزراعي — مزرعة الأشرف، سيوة · الزيتون', ''];
  S.forEach((s, si) => {
    out.push(`${si + 1}. ${s.t}`);
    s.q.forEach(q => {
      if (q.k === 'sub') { out.push(`  — ${q.t}`); return; }
      if (!answered(q)) { out.push(`  ${q.n} ${q.t}: —`); return; }
      const v = A[q.id];
      if (q.k === 'tb') {
        out.push(`  ${q.n} ${q.t}:`);
        const n = Math.max((q.pre || []).length, v.length);
        for (let r = 0; r < n; r++) {
          const cells = q.cols.map((c, ci) => q.pre?.[r]?.[ci] ?? v[r]?.[ci] ?? '');
          if (cells.some((x, ci) => (v[r]?.[ci] || '').trim())) out.push('     - ' + q.cols.map((c, ci) => `${c}: ${cells[ci] || '—'}`).join(' | '));
        }
      } else if (q.k === 'r' || q.k === 'c') out.push(`  ${q.n} ${q.t}: ${[Array.isArray(v.v) ? v.v.join('، ') : v.v, v.x].filter(Boolean).join(' — ')}`);
      else out.push(`  ${q.n} ${q.t}: ${v}`);
    });
    out.push('');
  });
  document.getElementById('sumtxt').value = out.join('\n');
}
let armed = false;
document.getElementById('mk').addEventListener('click', summary);
document.getElementById('cp').addEventListener('click', async () => {
  summary(); const m = document.getElementById('msg');
  try { await navigator.clipboard.writeText(document.getElementById('sumtxt').value); m.textContent = 'تم النسخ.'; }
  catch (e) { const t = document.getElementById('sumtxt'); t.focus(); t.select(); m.textContent = 'النص محدّد، انسخه يدويًا.'; }
});
document.getElementById('clr').addEventListener('click', () => {
  const m = document.getElementById('msg');
  if (!armed) { armed = true; m.textContent = 'اضغط مرة أخرى خلال 5 ثوانٍ لتأكيد مسح كل الإجابات.'; setTimeout(() => { armed = false; if (m.textContent.startsWith('اضغط')) m.textContent = ''; }, 5000); return; }
  armed = false; A = {}; save();
  main.querySelectorAll('input[type=text],input[type=number],input[type=date],textarea').forEach(el => { if (el.id !== 'sumtxt') el.value = ''; });
  main.querySelectorAll('input[type=radio],input[type=checkbox]').forEach(el => el.checked = false);
  document.getElementById('sumtxt').value = ''; m.textContent = 'تم مسح الإجابات.'; refresh();
});
const fAll = document.getElementById('f-all'), fP1 = document.getElementById('f-p1');
function filt(only) {
  document.querySelectorAll('.q[id^="w-"]').forEach(el => el.classList.toggle('hide', only && !el.classList.contains('p1')));
  fAll.classList.toggle('on', !only); fP1.classList.toggle('on', only);
}
fAll.addEventListener('click', () => filt(false));
fP1.addEventListener('click', () => filt(true));
filt(false);
document.getElementById('toc').addEventListener('click', e => { if (e.target.closest('a') && innerWidth < 1100) e.currentTarget.closest('details').open = false; });
refresh(); summary();
}
