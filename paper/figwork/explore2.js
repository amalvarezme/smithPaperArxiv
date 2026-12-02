async (page) => {
  const out = '/home/andresmarino/Documents/smithPaperArxiv/paper/figwork/screens/v3/';
  const browser = page.context().browser();
  const mask = async (p) => p.evaluate(() => {
    const reps = [[/\/home\/[a-z]+\/[^\s)"]*/g, '~/…'], [/\/tmp\/claude-[^\s)"]*/g, '~/…']];
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) { let t = n.nodeValue, o = t; for (const [r, s] of reps) t = t.replace(r, s); if (t !== o) n.nodeValue = t; }
    document.querySelectorAll('body *').forEach(e => { const cs = getComputedStyle(e); if (cs.position === 'fixed') { const r = e.getBoundingClientRect(); if (r.width < 130 && r.height < 130 && r.right > window.innerWidth - 170 && r.bottom > window.innerHeight - 170) e.style.visibility = 'hidden'; } });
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
  // AI history: click phase 8
  let [ctx, p] = await open('AI History');
  const box = await p.evaluate(() => {
    const els = [...document.querySelectorAll('text, tspan, div, span')].filter(e => e.children.length === 0 && /Scaffolding, declarat/.test(e.textContent));
    for (const e of els) { const r = e.getBoundingClientRect(); if (r.width > 0 && r.height > 0) return [r.x + r.width / 2, r.y + r.height / 2 + scrollY]; }
    return null;
  });
  if (box) { await p.evaluate(y => window.scrollTo(0, y - 400), box[1]); await p.waitForTimeout(500);
    const sy = await p.evaluate(() => scrollY); await p.mouse.click(box[0], box[1] - sy); await p.waitForTimeout(3000); }
  await mask(p); await p.mouse.move(2, 2); await p.waitForTimeout(800);
  await p.screenshot({ path: out + 'own-history-p8.png', fullPage: true });
  res.hist = await p.evaluate(() => document.documentElement.scrollHeight);
  await ctx.close();
  // PDF tab: style & redundancy
  [ctx, p] = await open('PDF Preview');
  const sb = p.getByRole('button', { name: /Style & redundancy/ }).first();
  if (await sb.count()) { await sb.click(); await p.waitForTimeout(6000); }
  await mask(p); await p.mouse.move(2, 2); await p.waitForTimeout(800);
  await p.screenshot({ path: out + 'own-style.png', fullPage: true });
  res.style = await p.evaluate(() => {
    const H = [...document.querySelectorAll('h1,h2,h3,h4,.panel__title,summary,[role=dialog]')].filter(e => e.offsetParent !== null).map(e => [Math.round(e.getBoundingClientRect().top + scrollY), e.textContent.trim().replace(/\s+/g, ' ').slice(0, 50)]);
    const dlg = [...document.querySelectorAll('[role=dialog],.modal,dialog')].filter(e => e.offsetParent !== null).map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.top + scrollY), Math.round(r.height), e.className]; });
    return { H: H.slice(0, 25), dlg };
  });
  await ctx.close();
  // PDF tab: suggested journals expanded
  [ctx, p] = await open('PDF Preview');
  const sj = p.locator('summary', { hasText: 'Suggested journals' }).first();
  if (await sj.count()) { await sj.scrollIntoViewIfNeeded(); await sj.click(); await p.waitForTimeout(3000); }
  await mask(p); await p.mouse.move(2, 2); await p.waitForTimeout(800);
  await p.screenshot({ path: out + 'own-journals.png', fullPage: true });
  res.journals = await p.evaluate(() => { const s = [...document.querySelectorAll('summary')].find(e => /Suggested journals/.test(e.textContent)); if (!s) return null; const r = s.getBoundingClientRect(); const d = s.parentElement.getBoundingClientRect(); return [Math.round(r.top + scrollY), Math.round(d.height)]; });
  await ctx.close();
  return JSON.stringify(res);
}
