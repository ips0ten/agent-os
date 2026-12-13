function check(frame) {
  const doc = frame.contentDocument;
  const result = document.querySelector('pre');
  const cases = [
    ['محطة الميدان', 'الاستلام اليوم'],
    ['محطة الحديقة', 'لا مواعيد متاحة'],
    ['محطة النهر', 'تعذّر جلب الموعد'],
  ];
  const rows = [];
  function expect(ok, message) { if (!ok) throw new Error(message); }
  try {
    for (const width of [390, 768, 1024, 1440]) {
      frame.style.width = width + 'px';
      const root = doc.documentElement;
      const summaries = [...doc.querySelectorAll('summary')];
      expect(root.clientWidth === width && root.scrollWidth <= width, `overflow @${width}`);
      expect(root.lang === 'ar' && frame.contentWindow.getComputedStyle(root).direction === 'rtl', 'RTL');
      expect(summaries.length === cases.length, 'station count');
      const boxes = summaries.map(el => el.getBoundingClientRect());
      for (let i = 1; i < boxes.length; i++) {
        const a = boxes[i - 1], b = boxes[i];
        expect(width < 768 ? b.top > a.bottom : b.top === a.top && b.right < a.left, `layout @${width}`);
      }
      for (const [i, button] of summaries.entries()) {
        const [name, expected] = cases[i];
        const panel = button.closest('details');
        expect(button.textContent.trim() === name && !panel.open, name);
        button.focus();
        const r = button.getBoundingClientRect();
        expect(doc.activeElement === button && r.width >= 24 && r.height >= 24, `target: ${name}`);
        expect(doc.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === button, `occluded: ${name}`);
        button.click();
        const text = panel.querySelector('p');
        expect(panel.open && text.getBoundingClientRect().height > 0 && text.innerText.includes(expected), expected);
        button.click();
        expect(!panel.open, `close: ${name}`);
      }
      rows.push(`${width}px: RTL, ${width < 768 ? '1' : '3'} column(s), 3 disclosures`);
    }
    result.textContent = ['PASS', ...rows].join('\n');
  } catch (error) {
    result.textContent = ['FAIL: ' + error.message, ...rows].join('\n');
  }
}
