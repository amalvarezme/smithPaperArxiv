async (page) => {
  const out = '/home/andresmarino/Documents/smithPaperArxiv/paper/figwork/screens/v3/';
  const browser = page.context().browser();
  const jobs = [
    [8811, '🧠 Concept Map & Model', 'case-concept'],
    [8811, '✨ Novelty & Findings', 'case-novelty'],
    [8811, 'AI History', 'case-history'],
    [8811, 'Telemetry and Costs', 'case-telemetry'],
    [8812, 'PDF Preview', 'own-pdf'],
    [8812, 'AI History', 'own-history'],
    [8812, 'Telemetry and Costs', 'own-telemetry'],
    [8812, '💡 Idea', 'own-idea'],
  ];
  const res = {};
  for (const [port, tab, name] of jobs) {
    const ctx = await browser.newContext({ viewport: { width: 773, height: 1000 }, deviceScaleFactor: 2 });
    const p = await ctx.newPage();
    await p.goto(`http://127.0.0.1:${port}/`); await p.waitForTimeout(3500);
    if (await p.getByRole('button', { name: /Light/ }).count() > 0) await p.getByRole('button', { name: /Light/ }).click();
    const btn = p.getByRole('button', { name: tab, exact: true }).first();
    if (!(await btn.count())) { res[name] = 'NO TAB'; await ctx.close(); continue; }
    await btn.click(); await p.waitForTimeout(6000);
    await p.evaluate(() => {
      const reps = [[/research-concept-physics-informed-[\w.-]*/gi, 'research-concept-[case]-r22.md'],[/physics-informed-machine-learning-for-hourly-energy-demand[\w.-]*/gi, '[case-proposal]'],[/Physics-informed (forecasting of|machine learning for) hourly energy demand[^"<]*/gi, 'Physics-informed forecasting study in building energy (title withheld)'],[/Interpretable Physics-Structured[^"<]*/gi, '[title withheld]'],[/Energy and Buildings/gi, '[venue withheld]'],[/Elsevier/gi, '[publisher]'],[/Jos[eé] Luis Ropero[ -]Lozano/gi, '[Author A]'],[/Ropero/gi, '[Author A]'],[/[a-z0-9._-]+@unal\.edu\.co/gi, '[e-mail]'],[/josePinns|Paper_EEIA/gi, '[case]'],[/\/home\/[a-z]+\/[^\s)"]*/g, '~/…']];
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n; while ((n = w.nextNode())) { let t = n.nodeValue, o = t; for (const [r, s] of reps) t = t.replace(r, s); if (t !== o) n.nodeValue = t; }
      document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e); if (cs.position === 'fixed') { const r = e.getBoundingClientRect(); if (r.width < 130 && r.height < 130 && r.right > window.innerWidth - 170 && r.bottom > window.innerHeight - 170) e.style.visibility = 'hidden'; } });
    });
    await p.mouse.move(2, 2); await p.waitForTimeout(1000);
    await p.screenshot({ path: out + name + '.png', fullPage: true });
    res[name] = await p.evaluate(() => {
      const H = [...document.querySelectorAll('h1,h2,h3,h4,.panel__title,summary')].filter(e => e.offsetParent !== null).map(e => [Math.round(e.getBoundingClientRect().top + scrollY), e.textContent.trim().replace(/\s+/g, ' ').slice(0, 60)]);
      return { height: document.documentElement.scrollHeight, heads: H.slice(0, 60), leak: /hourly-energy|Ropero|Energy and Buildings/i.test(document.body.innerText) };
    });
    await ctx.close();
  }
  return JSON.stringify(res);
}
