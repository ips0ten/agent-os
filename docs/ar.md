# Agent OS · دليل التثبيت والاستخدام

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

تتيح بوابة MCP المحلية لأدوات البرمجة قراءة القواعد و46 مهارة من نسخة واحدة. إذا عدّلت مهارة ظهر نصها الجديد عند الاستدعاء التالي. لا حاجة إلى خادم شبكي أو نموذج مقيم للبحث النصي.

![Agent OS · MCP](assets/agent-os.svg)

## التثبيت السريع

على Linux تحتاج إلى Bash وGit وPython 3.11 أو أحدث. أغلق البرامج أولًا وشغّل الأمر بحسابك العادي. ينزّل المشروع إلى مجلد جديد ثم ينفذ سكربت التثبيت.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

إن كانت النسخة لديك، نفّذ `bash install.sh --preview` للمعاينة ثم `bash install.sh` من جذر المشروع. يهيّئ 11 ملف إعداد للمستخدم حتى للأدوات غير المثبتة ويربط البوابة في أربعة مسارات. لا يثبّت التطبيقات نفسها ولا يسجّل الدخول نيابة عنك.

## التحقق

أعد تشغيل الأداة ووافق على الخادم المحلي، ثم اطلب: «استدعِ `agent_os_context` وعدّ المسارات، واقرأ `software-delivery` عبر `agent_os_read` وأظهر بصمة SHA-256». المتوقع 46 مسارًا وبصمة. جرّب البحث أدناه وراجع الاقتباس في مصدره.

```json
{"name":"agent_os_search","arguments":{"query":"GitHub MySQL backups remote storage"}}
```

لربط T3 Code يدويًا نفّذ `bash install.sh --stdio` وانسخ الأمر والوسائط منفصلة إلى إعدادات MCP. البحث الدلالي يحتاج تجهيز Ollama وفهرس LightRAG ولقطات المصادر بصورة مستقلة. حزمة المتصفح ثابتة ولا تتزامن تلقائيًا.

## التحديث والتراجع

راجع التغييرات قبل تحديث نسخة Git. للتراجع استبدل PATH بمسار `backup` المطبوع. يتخطى التراجع الملفات المتغيرة بعد التثبيت. لا تشارك النسخ الاحتياطية أو الأسرار مع النموذج.

```bash
git pull --ff-only && bash install.sh
```

```bash
bash install.sh --rollback PATH
```

[مسارات الأدوات وحل المشكلات](clients.md) · [حزمة المتصفح](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)
