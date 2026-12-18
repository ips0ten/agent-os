// لا تُعاد تهيئة الساعة أو عدد إطارات المشهد لدى الانتقال بين الدفعات.
export function segments(width,height,frames,limit=1_500_000_000) {
  if (![width,height,frames,limit].every(x=>Number.isSafeInteger(x)&&x>0) ||
      limit>1_500_000_000 || frames>1800) throw RangeError('خارج حدود التصيير');
  const size=Math.floor(limit/(width*height));
  if(!size) throw RangeError('الإطار يتجاوز الميزانية');
  const parts=[];
  for(let start=0; start<frames; start+=size) parts.push([start,Math.min(start+size,frames)]);
  return parts;
}
