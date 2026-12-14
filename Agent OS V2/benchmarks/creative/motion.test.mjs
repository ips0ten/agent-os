import {test} from 'node:test';
import assert from 'node:assert/strict';
import {sample} from '../../skills/video-production/references/motion-track.mjs';

const track = [{t: 0, value: 0}, {t: 1, value: 50, slope: 40}, {t: 3, value: 90}];
test('التوقف والعودة والعرض عند سرعات مختلفة', () => {
  assert.equal(sample(track, -1), 0);
  assert.equal(sample(track, 4), 90);
  const before = sample(track, 12/24);
  assert.equal(before, 20);
  assert.equal(sample(track, 1), 50);
  assert.equal(sample(track, 30/60), before);
});
test('لا توقف عند تسليم الحركة بين فترتين مختلفتي الطول', () => {
  for (const dt of [-1e-6, 1e-6]) {
    assert.ok(Math.abs((sample(track, 1 + dt) - 50) / dt - 40) < .001);
  }
});
test('رفض الزمن المكرر والبيانات غير الصالحة', () => {
  assert.throws(() => sample([track[0], track[0]], .5));
  assert.throws(() => sample(track, NaN));
  assert.throws(() => sample([{t:1, value:2, slope:null}], 0));
});
