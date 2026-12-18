# خريطة الوحدات المثبتة

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ. الروابط الداخلية للناشر نسبية لشجرته الكاملة.

## [chirlu/sox](https://github.com/chirlu/sox/tree/42b3557e13e0fe01a83465b672d89faddbe65f49)
`upstream/sox/` — 6 ملفًا، GPL وفق نص أدلة SoX.
اقرأ sox.1 لسلاسل المؤثرات وsoxi.1 للفحص وsoxformat.7 للصيغ.

## [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg/tree/f77f966ed096fac80006be3000222e09369536be)
`upstream/ffmpeg/` — 8 ملفًا، LGPL-2.1+ وفق LICENSE.md.
ابدأ بـ doc/filters.texi وابحث بعناوين المرشحات، ثم resampler.texi للتحويل وutils.texi لصياغة القيم.
- عند مراجعة الغلاف الجامع لدليل مرشحات `libavfilter` وروابط `See Also` افتح [دليل المرشحات الجامع](upstream/ffmpeg/doc/ffmpeg-filters.texi).
- عند مراجعة الغلاف الجامع لأدوات `libavutil` افتح [دليل الأدوات الجامع](upstream/ffmpeg/doc/ffmpeg-utils.texi).
- عند توثيق الإسناد أو التحقق من المرجعية ومؤلفي FFmpeg راجع [بيان المؤلفين](upstream/ffmpeg/doc/authors.texi).

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ عند البحث عبر FTS5 أو فحص المراجع أقرن المصطلح العربي بنظيره الإنجليزي الدقيق أو اسم المرشح/الأداة لتجنب نتائج فارغة، ثم طابق النص الأصلي:
- قياس الجهارة والذروة الحقيقية ← `ebur128` أو `loudnorm` أو `true peak`
- خفض الموسيقى تحت الحوار بالضغط الجانبي (Sidechain Compression) ← `sidechaincompress`
- إعادة أخذ العينات وتحويل المعدل ← `resampler` أو `aresample`
- فحص رأس الملف الصوتي ومعدل العينات ← `soxi` أو `sample rate`

## تخصصات السينما المحلية
[تصميم الصوت](cinema-sound.md).
