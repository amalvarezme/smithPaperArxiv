async (page) => {
  const out = '/home/andresmarino/Documents/smithPaperArxiv/paper/figwork/screens/v3/';
  const browser = page.context().browser();
  const prep = async (p) => p.evaluate(() => {
    const reps = [[/\/home\/[a-z]+\/[^\s)"]*/g, '~/…'], [/\/tmp\/claude-[^\s)"]*/g, '~/…']];
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) { let t = n.nodeValue, o = t; for (const [r, s] of reps) t = t.replace(r, s); if (t !== o) n.nodeValue = t; }
    document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e); if (cs.position === 'fixed' || cs.position === 'sticky') { const r = e.getBoundingClientRect(); const small = r.width < 130 && r.height < 130 && r.right > window.innerWidth - 170 && r.bottom > window.innerHeight - 170; if (small || e.matches('.topbar, header, nav, .tabs, [class*=tab-bar], [class*=tabbar]')) e.style.visibility = 'hidden'; } });
  });
  const open = async (tab) => {
    const ctx = await browser.newContext({ viewport: { width: 773, height: 1000 }, deviceScaleFactor: 2 });
    const p = await ctx.newPage();
    await p.goto('http://127.0.0.1:8812/'); await p.waitForTimeout(3500);
    if (await p.getByRole('button', { name: /Light/ }).count() > 0) await p.getByRole('button', { name: /Light/ }).click();
    await p.getByRole('button', { name: tab, exact: true }).first().click(); await p.waitForTimeout(6000);
    return [ctx, p];
  };
  const res = {};
  // AI history, phase 8, with sticky bars hidden
  let [ctx, p] = await open('AI History');
  const box = await p.evaluate(() => {
    const els = [...document.querySelectorAll('text, tspan, div, span')].filter(e => e.children.length === 0 && /Scaffolding, declarat/.test(e.textContent));
    for (const e of els) { const r = e.getBoundingClientRect(); if (r.width > 0 && r.height > 0) return [r.x + r.width / 2, r.y + r.height / 2 + scrollY]; }
    return null;
  });
  if (box) { await p.evaluate(y => window.scrollTo(0, y - 400), box[1]); await p.waitForTimeout(500);
    const sy = await p.evaluate(() => scrollY); await p.mouse.click(box[0], box[1] - sy); await p.waitForTimeout(3000); }
  await p.evaluate(() => window.scrollTo(0, 0)); await prep(p); await p.mouse.move(2, 2); await p.waitForTimeout(800);
  await p.screenshot({ path: out + 'own-history-p8.png', fullPage: true });
  await ctx.close();
  // style modal as an element
  [ctx, p] = await open('PDF Preview');
  await p.getByRole('button', { name: /Style & redundancy/ }).first().click(); await p.waitForTimeout(7000);
  await prep(p);
  const modal = await p.evaluate(() => {
    const c = [...document.querySelectorAll('body *')].filter(e => { const cs = getComputedStyle(e); return (cs.position === 'fixed' || cs.position === 'absolute') && e.offsetHeight > 300 && /blocks analyzed/.test(e.textContent); });
    c.sort((a, b) => a.offsetHeight - b.offsetHeight);
    const m = c[0]; if (!m) return null;
    m.style.maxHeight = 'none'; m.style.height = 'auto'; m.style.overflow = 'visible'; m.style.position = 'absolute'; m.style.top = '0px';
    m.querySelectorAll('*').forEach(x => { const cs = getComputedStyle(x); if (cs.overflowY === 'auto' || cs.overflowY === 'scroll') { x.style.maxHeight = 'none'; x.style.overflow = 'visible'; } });
    m.id = 'style-modal-capture'; return [m.className, m.offsetHeight];
  });
  res.modal = modal;
  if (modal) { await p.waitForTimeout(600); await p.locator('#style-modal-capture').screenshot({ path: out + 'own-style-modal.png' }); }
  await ctx.close();
  // suggested journals: run the search
  [ctx, p] = await open('PDF Preview');
  const sj = p.locator('summary', { hasText: 'Suggested journals' }).first();
  await sj.scrollIntoViewIfNeeded(); await sj.click(); await p.waitForTimeout(1500);
  await p.getByRole('button', { name: 'Search journals', exact: true }).first().click();
  for (let i = 0; i < 40; i++) { await p.waitForTimeout(3000); const done = await p.evaluate(() => !/No search yet|Searching/i.test([...document.querySelectorAll('summary')].find(e => /Suggested journals/.test(e.textContent)).parentElement.innerText)); if (done) break; }
  await p.waitForTimeout(1500); await prep(p); await p.mouse.move(2, 2);
  const det = await p.evaluate(() => { const s = [...document.querySelectorAll('summary')].find(e => /Suggested journals/.test(e.textContent)); const d = s.parentElement; d.id = 'journals-capture'; return [Math.round(d.getBoundingClientRect().top + scrollY), d.offsetHeight, d.innerText.slice(0, 600)]; });
  res.journals = det;
  await p.locator('#journals-capture').screenshot({ path: out + 'own-journals.png' });
  await ctx.close();
  return JSON.stringify(res);
}
