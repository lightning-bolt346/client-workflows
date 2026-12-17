// Run in the Drive folder tab with javascript_tool after replacing __NAME__ with the exact file name (e.g. 7.mp4).
// Does the whole click sequence in one call: select row -> toolbar Download -> "Download anyway" if Drive asks.
// Returns one word plus detail: CLICKED | CLICKED_ANYWAY | NO_ROW | NO_BUTTON
(async () => {
  const NAME = '__NAME__', base = NAME.replace(/\.[^.]+$/, '');
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const first = el => (el.innerText || '').split('\n').map(s => s.trim()).filter(Boolean)[0] || '';
  // Close any dialog left open from an earlier click so it can't block this one.
  [...document.querySelectorAll('[role=dialog] button, [role=alertdialog] button')].find(b => /^cancel$/i.test(b.innerText.trim()))?.click();
  await sleep(500);
  let row;
  for (let i = 0; i < 20 && !row; i++) {   // rows load lazily: scroll the list until the file appears
    row = [...document.querySelectorAll('[role=row]')].find(r => { const t = first(r); return t === NAME || t === base; });
    if (!row) { (document.querySelector('[role=grid]')?.parentElement || document.scrollingElement).scrollBy(0, 600); await sleep(400); }
  }
  if (!row) return 'NO_ROW ' + NAME;
  row.scrollIntoView({ block: 'center' });
  const cell = row.querySelector('[role=gridcell]') || row;
  cell.dispatchEvent(new MouseEvent('mousedown', { bubbles: true })); cell.dispatchEvent(new MouseEvent('mouseup', { bubbles: true })); cell.click();
  await sleep(700);
  const btn = [...document.querySelectorAll('[aria-label]')].find(e => /^download$/i.test(e.getAttribute('aria-label')) && e.offsetParent);
  if (!btn) return 'NO_BUTTON toolbar Download not found';
  btn.click();
  for (let i = 0; i < 120; i++) {          // big files: Drive scans first ("Scanning for viruses…", up to ~60 s), then asks "Download anyway"
    await sleep(500);
    const anyway = [...document.querySelectorAll('button, [role=button], a')].find(b => /download anyway/i.test(b.innerText || ''));
    if (anyway) { anyway.click(); return 'CLICKED_ANYWAY ' + NAME; }
  }
  return 'CLICKED ' + NAME;
})()
