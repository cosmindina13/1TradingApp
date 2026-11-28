// Templates: a template is positions + roles + measure spec, NEVER data.
//
// Loading REPLACES; it never merges. Two lines on the same minute make "which peak did
// you mean" unanswerable, so a load always starts from an empty store - that is what
// clearAll() is for, and why the id counter resets with it.
//
// One broken file must never break the page: the manifest is fetched with allSettled and
// a loss is logged, not thrown.
export function initTemplates(CTX) {
  const {
    LINES, LINE_IDS, scheduleState, CREATE, log,
    TEMPLATE_DIR, TEMPLATE_FILES, templatesByName, templateNames, stateObject, lines,
  } = CTX;

// ---- template loading: REPLACE, never merge -------------------------------
// Clearing first is the whole point: two lines on the same minute make "which
// peak did you mean" unanswerable, so a load always starts from an empty store.
function clearAll() {
  const n = lines.length;
  for (const rec of lines.slice()) LINES.removeLine(rec);
  LINE_IDS.reset();         // id space is free again -> a reload is reproducible
  scheduleState();
  return n;
}

function loadLines(lineSpecs) {
  const cleared = clearAll();
  const made = [];
  for (const spec of (lineSpecs || [])) {
    if (!spec || spec.t === undefined) continue;
    made.push(CREATE.createLine({ t: spec.t, role: spec.role, label: spec.label }));
  }
  scheduleState();
  log('loadLines: replaced ' + cleared + ' line(s) -> ' + made.length + ' (' +
      made.map(r => r.id + '@' + r.t).join(', ') + ')', 'ok');
  return made.map(r => r.id);
}

const templateSel = document.getElementById('template');
const templateNameInput = document.getElementById('template-name');

// A template is positions + roles + measure spec. A `bar` on a line means data
// leaked in -- that is a bug in the file, not something to load and hope about.
function validateTemplate(spec) {
  if (!spec || typeof spec !== 'object') throw new Error('not an object');
  if (spec.schema !== 'miniend.state/1') throw new Error('schema ' + spec.schema);
  if (!Array.isArray(spec.lines) || !spec.lines.length) throw new Error('no lines');
  for (const l of spec.lines) {
    if (l && Object.prototype.hasOwnProperty.call(l, 'bar'))
      throw new Error('line ' + l.id + ' carries data (bar) — a template is positions only');
    if (!l || typeof l.t !== 'string' || !/^\d{2}:\d{2}$/.test(l.t))
      throw new Error('line ' + (l && l.id) + ' has no HH:MM t');
  }
  return spec;
}

async function fetchTemplate(file) {
  const res = await fetch(TEMPLATE_DIR + file, { cache: 'no-store' });
  if (!res.ok) throw new Error('HTTP ' + res.status);
  return validateTemplate(await res.json());
}

// ONE missing/broken file must never break the page: allSettled, log the loss,
// carry on with the rest of the manifest.
const templateReady = (async () => {
  const settled = await Promise.allSettled(TEMPLATE_FILES.map(fetchTemplate));
  settled.forEach((r, i) => {
    const file = TEMPLATE_FILES[i], name = file.replace(/\.json$/, '');
    if (r.status === 'fulfilled') {
      templatesByName.set(name, r.value);
      templateNames.push(name);
      if (templateSel) {
        const opt = document.createElement('option');
        opt.value = name;
        opt.textContent = name + ' · ' + r.value.lines.length + ' lines';
        templateSel.appendChild(opt);
      }
    } else {
      log('template ' + file + ' unavailable: ' + ((r.reason && r.reason.message) || r.reason), 'warn');
    }
  });
  log('templates: ' + templateNames.length + '/' + TEMPLATE_FILES.length + ' loaded · ' +
      (templateNames.join(', ') || 'none'), templateNames.length === TEMPLATE_FILES.length ? 'ok' : 'warn');
  return templateNames.slice();
})();

function loadTemplate(name) {
  const spec = templatesByName.get(name);
  if (!spec) {
    log('loadTemplate: unknown template ' + name + ' (available: ' + (templateNames.join(', ') || 'none') + ')', 'bad');
    return null;
  }
  const ids = loadLines(spec.lines);
  if (templateNameInput) templateNameInput.value = name;
  log('template ' + name + ' loaded -> ' + ids.join(', '), 'ok');
  return ids;
}

// Save-as-template = the live state MINUS every runtime field, plus a name.
function templateObject(name) {
  const s = stateObject();
  return {
    schema: 'miniend.state/1',
    name: String(name),
    section: s.section,
    days: s.days,
    lines: s.lines.map(l => ({ id: l.id, t: l.t, role: l.role, label: l.label })),   // never `bar`
    measure: s.measure,
  };
}

function saveTemplate(rawName) {
  const name = String(rawName || '').trim().replace(/[^A-Za-z0-9._-]+/g, '_').replace(/^[_.-]+|[_.-]+$/g, '');
  if (!name) { log('save template: a name is required', 'bad'); return null; }
  if (!lines.length) { log('save template: the line set is empty, nothing to save', 'bad'); return null; }
  const text = JSON.stringify(templateObject(name), null, 2);
  // the same Blob + <a download> pattern save() uses, so it works with no server
  const blob = new Blob([text], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = name + '.json';
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1000);
  const info = { name, file: name + '.json', chars: text.length, lines: lines.length, json: text };
  window.__lastTemplate = info;
  log('template downloaded ' + info.file + ' · ' + info.lines + ' lines · ' + info.chars + ' chars', 'ok');
  return info;
}

if (templateSel) templateSel.addEventListener('change', async () => {
  if (!templateSel.value) return;
  await templateReady;                    // the picker can be touched before the fetch lands
  loadTemplate(templateSel.value);
});
const loadTplBtn = document.getElementById('load-template');
if (loadTplBtn) loadTplBtn.addEventListener('click', async () => {
  await templateReady;
  loadTemplate(templateSel.value || templateNames[0]);
});
const saveTplBtn = document.getElementById('save-template');
if (saveTplBtn) saveTplBtn.addEventListener('click', () => saveTemplate(templateNameInput && templateNameInput.value));

  return { clearAll, loadLines, loadTemplate, templateObject, saveTemplate, templateReady };
}
