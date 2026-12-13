// الزمن بالثواني والميل بوحدة قيمة/ثانية. لا حالة مشتركة بين الإطارات.
export function sample(keys, time) {
  if (!Array.isArray(keys) || !keys.length || !Number.isFinite(time)) {
    throw new TypeError('يلزم مسار غير فارغ وزمن محدود');
  }
  for (const [i, key] of keys.entries()) {
    if (!key || ![key.t, key.value, key.slope === undefined ? 0 : key.slope].every(Number.isFinite)
        || (i > 0 && key.t <= keys[i - 1].t)) {
      throw new RangeError('المفاتيح أرقام محدودة بأزمنة متزايدة');
    }
  }
  if (time <= keys[0].t) return keys[0].value;
  const right = keys.findIndex(key => key.t >= time);
  if (right === -1) return keys.at(-1).value;
  const a = keys[right - 1], b = keys[right];
  const duration = b.t - a.t;
  const u = (time - a.t) / duration;
  const smooth = u * u * (3 - 2 * u);
  return a.value * (1 - smooth) + b.value * smooth
    + duration * u * (1 - u) * ((1 - u) * (a.slope ?? 0) - u * (b.slope ?? 0));
}
