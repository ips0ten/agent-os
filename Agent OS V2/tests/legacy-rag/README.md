# أرشيف القرار 001

هذه الاختبارات ليست جزءًا من محرك المعرفة أو مسار القبول. تبقى مواد التجربة للإسناد التاريخي فقط، ولا تُفعَّل من MCP. لا تغيّر `inputs.sha256` لتمرير المقارنة. يشير اسم `PLAN.md` التاريخي إلى النسخة المنقولة نفسها.

من جذر V2، وبالبيئة التاريخية إن كانت متاحة، يمكن التحقق من سلامة الأرشيف بلا تشغيل خدمة نماذج:

```bash
.expert-graph/venv/bin/python -B -m unittest discover -s tests/legacy-rag
.expert-graph/venv/bin/python -B -m unittest discover -s tests/legacy-rag/rag_passage_representation
```

نتيجة المقارنة الأصلية المعروفة: ثلاثة اختبارات سليمة وخطأ بصمات في `test_only_the_two_pinned_development_sets` يبدأ عند `expert_graph/contract.py`. لم تُعدّل قيم البصمات أو بوابات التقييم.
