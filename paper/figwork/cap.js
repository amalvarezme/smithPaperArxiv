async (page) => {
  const out = '/home/andresmarino/Documents/smithPaperArxiv/paper/figwork/screens/v2/';
  const browser = page.context().browser();
  const prep = async (p) => {
    for (const frame of p.frames()) await frame.evaluate(() => {
      const reps = [
        [/research-concept-physics-informed-[\w.-]*/gi, 'research-concept-[case]-r22.md'],
        [/physics-informed-machine-learning-for-hourly-energy-demand[\w.-]*/gi, '[case-proposal]'],
        [/Physics-informed (forecasting of|machine learning for) hourly energy demand[^"<]*/gi, 'Physics-informed forecasting study in building energy (title withheld)'],
        [/Interpretable Physics-Structured[^"<]*/gi, '[title withheld]'],
        [/Energy and Buildings/gi, '[venue withheld]'], [/Elsevier/gi, '[publisher]'],
        [/Jos[eé] Luis Ropero[ -]Lozano/gi, '[Author A]'], [/Ropero/gi, '[Author A]'],
        [/Jorge Iv[aá]n Montes[ -]Monsalve/gi, '[Author B]'], [/Andr[eé]s Marino [AÁ]lvarez[ -]Meza/gi, '[Author C]'],
        [/[a-z0-9._-]+@unal\.edu\.co/gi, '[e-mail]'], [/josePinns|Paper_EEIA/gi, '[case]'],
        [/\/home\/[a-z]+\/[^\s)"]*/g, '~/…']];
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n; while ((n = w.nextNode())) { let t = n.nodeValue, o = t; for (const [r, s] of reps) t = t.replace(r, s); if (t !== o) n.nodeValue = t; }
      document.querySelectorAll('input,textarea').forEach(e => { for (const [r, s] of reps) e.value = (e.value || '').replace(r, s); });
      document.querySelectorAll('select option').forEach(op => { for (const [r, s] of reps) op.textContent = op.textContent.replace(r, s); });
      document.querySelectorAll('span,div').forEach(e => { if (e.children.length <= 2 && /^\s*[\d,]+\s*tokens\s*$/i.test(e.textContent)) e.style.display = 'none'; });
      document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e); if (cs.position === 'fixed') { const r = e.getBoundingClientRect(); if (r.width < 130 && r.height < 130 && r.right > window.innerWidth - 170 && r.bottom > window.innerHeight - 170) e.style.visibility = 'hidden'; } });
    }).catch(() => {});
  };
  // [port, tab, name, cssWidth, theme]
  const shots = [
    [8811, 'Pipeline and Progress', 'pipeline', 773, 'dark'],
    [8811, '💡 Idea', 'idea', 562], [8811, '🧭 Paper Type', 'paper-type', 562],
    [8811, '🧠 Concept Map & Model', 'concept', 773], [8811, '🧪 Experiments', 'experiments', 773],
    [8811, '✨ Novelty & Findings', 'novelty', 623], [8811, 'Paper Sections', 'sections', 562],
    [8811, 'AI History', 'ai-history', 562], [8811, 'Smith Doctor', 'doctor', 562], [8811, 'Archify Flow', 'archify', 562]];
  const only = globalThis.__only;
  const res = [];
  for (const [port, tab, name, w, theme] of shots) {
    if (only && !only.includes(name)) continue;
    const ctx = await browser.newContext({ viewport: { width: w, height: 1000 }, deviceScaleFactor: 2 });
    const p = await ctx.newPage();
    await p.goto(`http://127.0.0.1:${port}/`); await p.waitForTimeout(3500);
    const isDark = await p.getByRole('button', { name: /Light/ }).count() > 0;
    if (theme === 'dark' && !isDark) await p.getByRole('button', { name: /Dark/ }).click();
    if (theme !== 'dark' && isDark) await p.getByRole('button', { name: /Light/ }).click();
    await p.getByRole('button', { name: tab, exact: true }).first().click();
    await p.waitForTimeout(5000);
    await prep(p); await p.mouse.move(2, 2); await p.waitForTimeout(1200);
    await p.screenshot({ path: out + name + '.png', fullPage: true });
    const txt = await p.evaluate(() => document.body.innerText);
    res.push(name + (/hourly-energy|Ropero|Energy and Buildings|246,850/i.test(txt.replace(/\n/g, ' ')) ? ' CHECK' : ' clean'));
    await ctx.close();
  }
  for (const [u, name] of [['http://127.0.0.1:8811/api/atlas/view', 'case-atlas'], ['http://127.0.0.1:8812/api/atlas/view', 'own-atlas']]) {
    if (only && !only.includes(name)) continue;
    const ctx = await browser.newContext({ viewport: { width: 562, height: 352 }, deviceScaleFactor: 2 });
    const p = await ctx.newPage();
    await p.goto(u); await p.waitForTimeout(7000);
    await prep(p); await p.mouse.move(2, 2); await p.waitForTimeout(800);
    await p.screenshot({ path: out + name + '.png' });
    const txt = await p.evaluate(() => document.body.innerText);
    res.push(name + (/hourly-energy|Ropero|Energy and Buildings/i.test(txt) ? ' CHECK' : ' clean'));
    await ctx.close();
  }
  return res;
}
