# `Pinned Core` والأرشيف الدائم المفهرس بـ `FTS5` — `structured-memory`

يوفّر [session_archive.py](../../../scripts/session_archive.py) مخزناً خاصاً دائمًا يكمّل [temporal_memory.py](temporal_memory.py) دون تعديل `.ai/` أو المساس بإعدادات المضيف.

## 1. ثوابت `Pinned Core` (لا يُضغط ولا يُحذف تلقائياً)

- يُستخدم `pin` لتثبيت القيود المعمارية وقواعد المشروع الحرجة في `Pinned Core` بصيغة خام (`bytes` + `sha256`).
- يُمنع منعاً باتاً ضغط `Pinned Core` أو اقتطاعه أو حذفه تلقائياً عند أي عملية ضغط أو أخذ لقطة أو تمهيد؛ تُدرج البنود المثبتة حرفياً (`verbatim`) في كل `snapshot` وكل `bootstrap`.
- لا يُستبدل `pin_id` نشط صامتاً؛ وفك التثبيت عبر `unpin` يتطلب `--consent` و`--reason` صريحين مع بقاء السجل التاريخي محفوظاً في `ledger.jsonl`.

## 2. الأرشيف الكامل وفهرسة `FTS5` والاسترجاع `byte-exact`

- يُحفظ كل سجل جلسة ككتلة محتوى (`blobs/<sha256>.bin`) غير قابلة للتعديل، مقترنة بسجل إلحاقي متسلسل التجزئة (`ledger.jsonl` بـ `prev_record_sha256` و`record_sha256`) وفهرس `SQLite FTS5` (`entries_fts`).
- تُطبع النصوص العربية والإنجليزية في `entries_fts` للبحث المرن (إزالة التشكيل وتوحيد الألف)، بينما تبقى البايتات الأصلية سليمة 100% في `blobs/`.
- يدعم الاسترجاع عبر `get --raw` و`restore-snapshot --raw` استعادة **بايت-ببايت (`byte-exact`)** تشمل نهايات الأسطر `CRLF` (`\r\n`) و`\r` المفردة و`UTF-8` دون تحويل تلقائي لـ `\n`.

## 3. العزل، الأمان، والمخزن الخاص خارج Git

- **المخزن الخاص خارج Git:** المسار الافتراضي `$AGENT_OS_SESSION_STORE` أو `$XDG_DATA_HOME/agent-os-v2/session-archive` بصلاحيات `0700` للمجلد و`0600` للملفات. يُرفض أي مسار يقع داخل مستودع `.git` أو يمر عبر رابط رمزي (`symlink`).
- **بوابة الموافقة الصريحة:** كل عملية كتابة أو جمع (`pin`, `unpin`, `append`, `fork`, `snapshot`) تفشل برمز خروج غير صفري إذا غاب `--consent` / `consent=True`. لا يوجد جمع خلفي أو تلقائي.
- **منع كتابة الأسرار تلقائياً:** يفحص `scan_for_secrets` النص والعنوان وأسماء الملفات (`.env`, `*.pem`, `*.key`, `id_rsa`, `sk-`, `ghp_`, `AKIA`, `Bearer`, `password=`, إلخ) ويرفض الكتابة قبل لمس القرص.
- **فصل المشاريع والتفرعات:** كل استعلام `search` أو `pins` أو `get` أو `tree` معزول بصرامة وفق `project_id` و`session_id` و`branch_id`.

## 4. أوامر CLI والتحقق

```sh
python3 -B scripts/session_archive.py pin --project myproj --pin-id CORE-1 --title "ثابت" --text "لا تحذف السجل" --consent
python3 -B scripts/session_archive.py append --project myproj --session s1 --text "ملاحظة موثقة" --consent
python3 -B scripts/session_archive.py search --project myproj --query "ملاحظة"
python3 -B scripts/session_archive.py get --project myproj --entry-id <entry_id> --raw
python3 -B scripts/session_archive.py verify --project myproj
python3 -B -m unittest scripts/test_session_archive.py -v
```

- لعمليات لقطة ما قبل الضغط، والتمهيد بعد الضغط، والتشعب الشجري `/tree` راجع [context-and-session-ops](../../context-and-session-ops/SKILL.md) ودليل [التمهيد والتشعب](../../context-and-session-ops/references/compaction-bootstrap-and-tree.md).
- شاهد التحقق الآلي: [test_session_archive.py](../../../scripts/test_session_archive.py).
