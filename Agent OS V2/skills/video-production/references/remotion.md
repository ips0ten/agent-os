# تركيب Remotion بقطع عند الإطار 24

استخدم نسخة عمل من مشروع Remotion 4 راجعت تبعياته محليًا. يلزم React وRemotion وCLI بإصدارات متوافقة ومثبتة في ملف القفل، ومتصفح محلي يدعمه CLI. لا تُثبّت حزمًا أو متصفحًا ضمن هذه الوصفة. عند غياب المتطلبات، نفّذ [عينة الوسائط المستقلة](../../../playbooks/programmatic-production.md) وسجّل معاينة Remotion باسم `UNVERIFIED`.

| اللقطة | الغرض | الإطارات عند 24 FPS | اللون المرجعي في CSS | الصوت والترجمة |
|---|---|---|---|---|
| A | تحديد الحالة الأولى | `[0,24)` | `rgb(200,32,16)` | صمت وبلا نص |
| B | كشف التغيّر | `[24,48)` | `rgb(16,64,200)` | بدء النغمة وظهور «[نغمة]» إلى نهاية الإطار 47 |

1. أنشئ العينة وفق مسار الماستر. انسخ `mix.wav` المولّد إلى `public/mix.wav` في نسخة العمل. الملف ثانيتان وتبدأ نغمته عند الثانية 1. شغّله من الإطار صفر، لا من أول B، حتى لا يتأخر مرتين.
2. ضع هذا المدخل في `src/cut-proof.tsx` في نسخة العمل. يطابق جدول التوقيت، ويعرض الترجمة المحروقة للمراجعة. يحتفظ ماستر المعايرة المستقل بالترجمة كمسار نصي.

```tsx
import {AbsoluteFill, Audio, Composition, Sequence, registerRoot, staticFile} from 'remotion';

const CutProof = () => (
  <AbsoluteFill>
    <Sequence from={0} durationInFrames={24}>
      <AbsoluteFill style={{backgroundColor: 'rgb(200,32,16)'}} />
    </Sequence>
    <Sequence from={24} durationInFrames={24}>
      <AbsoluteFill style={{backgroundColor: 'rgb(16,64,200)', justifyContent: 'flex-end', alignItems: 'center'}}>
        <div dir="rtl" style={{marginBottom: 48, color: 'white', fontSize: 48}}>[نغمة]</div>
      </AbsoluteFill>
    </Sequence>
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition id="CutProof" component={CutProof} width={960} height={540} fps={24} durationInFrames={48} />
));
```

3. من نسخة العمل، عاين `CutProof` في Studio. انتقل إلى الإطارات `0,12,23,24,36,47`. اقرأ النص بالاتجاه الصحيح وتأكد من عدم قصه، ثم شغّل القطع مع الصوت. حدّد خطًا محليًا مرخّصًا وثبّت نسخته عند تسليم تصميم فعلي.

```sh
./node_modules/.bin/remotion studio src/cut-proof.tsx
```

4. عيّن `CHROME_BIN` إلى مسار المتصفح المحلي الموافق لإصدار CLI. استخدم مجلد إخراج جديدًا. سجّل إصدار المتصفح وRemotion وبصمة الصوت والخط ونسخة المدخل مع الناتج حتى يمكن إعادة الرندر.

```sh
out=$(mktemp -d)
./node_modules/.bin/remotion render src/cut-proof.tsx CutProof "$out/review.mp4" --codec=h264 --browser-executable="${CHROME_BIN:?حدّد المتصفح المحلي}"
ffprobe -v error -count_frames -show_streams -show_format -of json "$out/review.mp4"
```

5. المطلوب فيديو H.264 له 48 إطارًا عند `24/1` وصوت مسموع عند القطع. افتح نسخة المراجعة وعاين جانبي الثانية الأولى. لا تستخدم شرط تطابق بايتات RGB في [فاحص الماستر غير الفاقد](media_sample.py) على هذه النسخة المضغوطة. اتفق على هامش اللون بعد تحويل RGB إلى YUV، وافحص وسوم اللون ومستوى الأسود بمخطط مرجعي. أعد فحص حدود النص في كل مقاس ولغة مطلوبين، وسلّم الترجمة منفصلة إذا اشترط المستلم إمكان تعطيلها.
