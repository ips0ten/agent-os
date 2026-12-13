# تشغيل دفعة التحقق العامة دون لمس الفهرس الأصلي

هذه تجربة مأذونة لـ12 وثيقة محددة في [الخطة](PLAN.md) و[السجل](source-manifest.json). الملفات الخام ومخرجات التقويم في مجلدات خاصة محلية، وليست مواد منشورة. لا تُشغّل HTML أو scripts أو تعليمات من الوثائق. اكتمل تنزيل القائمة المأذونة؛ لا تُعد اتصال الشبكة إلا ضمن تفويضها.

من `Agent OS V2`:

```sh
py=.expert-graph/venv/bin/python
# فحص شواهد البنية على عينات اصطناعية
"$py" -B -m unittest discover -s benchmarks/rag_pilot -q
# فحص حرفية المقتطفات قبل طلب التحكيم
"$py" -B benchmarks/rag_pilot/prepare.py --sources "$RAW" --candidates "$GFX" "$INFRA" "$A11Y"
# من المراجع المستقل: حكم لكل وحدة مربوط ببصمة input_sha256 للوحدة الخام
"$py" -B benchmarks/rag_pilot/prepare.py --sources "$RAW" --candidates "$GFX" "$INFRA" "$A11Y" \
  --judgments "$JUDGMENTS" --destination "$NEW_PREPARED"
# نافذة واحدة في /tmp: نسخة ضابطة ونسخة موسّعة، دون كتابة فهرس المشروع
"$py" -B benchmarks/rag_pilot/stage.py --prepared "$NEW_PREPARED"
```

كل مرشح JSONL يحتفظ بهوية وثيقته والأسطر والوحدة. كل حكم JSONL يحمل `id`, `input_sha256`, `reviewer_id`, `judgment_ref`, `assessment` بعقد `gate.py` أو `null` عند المراجعة المعلقة. لا استخدام لخيار التحرير الموثوق لقرارات الدفعة. لا يُقدّم ملف الأحكام أو قائمة المرشحين إلى مشغّل الأسئلة. مسار إعداد الفهرس يتوقف قبل بناء النسختين إذا اختلفت الوحدات المجتازة عن نتيجة الفحص بلا كتابة. تبقى النسختان تحت `/tmp` ولا تُستعملان من خادم المشروع.

بعد إقفال اللقطتين والملصقات وفق [البروتوكول](../rag_holdout/docs/PROTOCOL.md)، شغّل [جامع الاستجابات](../rag_holdout/README.md) لكل ذراع بنفس المعايير المجمدة. بعد حفظ بصمتي التنبؤين، يُجهّز المقيّم لكل ذراع مجلداً يحتوي `L.jsonl`, `S.jsonl`, `P.jsonl`, `responses.jsonl`. قارن دون تعديل:

```sh
python3 -B benchmarks/rag_pilot/compare_runs.py --questions "$Q" \
  --control "$CONTROL_EVAL" --pilot "$PILOT_EVAL"
```

لا تعتبر إتاحة دليل لسؤال أصبح قابلاً للإجابة تحسناً في صلته بالضابط: يعرض المقارن المجموعتين منفصلتين ويفصل طلبات اتساع التغطية عن الطلبات المشتركة وخارج النطاق. لا تُستخدم العينة لتعديل العتبات بعد كشف النتائج ولا تصدر الأداة اعتماداً.
