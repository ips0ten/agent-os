---
name: linux-sysadmin-and-local-infra
description: دليل تشغيل محلي وتحقق وتراجع لخدمة Linux أو Compose أو Caddy أو خادم نماذج محلي دون تنفيذ حي بلا إذن.
composition: upstream-first
---

# إدارة أنظمة Linux والبنية المحلية

معرّف المخرج الرئيسي `local-infra-runbook`. لا يُنفَّذ أي تعديل على مضيف حي أو خدمة دائمة دون [بوابة الحماية](../security-guardrails/SKILL.md) (`approval-card`) وإذن صريح.

## 1. تشديد خدمات `systemd` والوحدات غير الجذرية (`Quadlet`)

1. عرّف سياسة إعادة التشغيل (`Restart=on-failure`، `StartLimitBurst`) وراقب الحياة عبر `WatchdogSec` وقيود الصلاحيات (`ProtectSystem=full`، `ProtectHome=true`، `NoNewPrivileges=yes`).
2. للبيئات الخالية من الجذر (rootless) استخدم وحدات [Podman Quadlet](references/upstream/podman/docs/source/markdown/podman-systemd.unit.5.md) لتوليد وحدات `systemd --user` معزولة.
3. افحص صحة ملف الوحدة نظرياً قبل أي تطبيق عبر `systemd-analyze verify` و`systemd-analyze security`.
4. عند الحاجة لصلاحيات `root` لا تطلب كلمة المرور في الدردشة؛ سلّم سكربت `apply-*.sh` و`rollback-*.sh` للمستخدم.

## 2. ترتيب التبعيات الصحية (`Compose`) والوكيل العكسي (`Caddy`)

1. اربط التبعيات في الحاويات بـ`healthcheck` و`condition: service_healthy` وفق [مواصفة Compose](references/upstream/compose-spec/spec.md)، ولا تكتفِ ببدء العملية.
2. اضبط الوكيل العكسي عبر [موجه reverse_proxy في Caddy](references/upstream/caddy/src/docs/markdown/caddyfile/directives/reverse_proxy.md) مع فحص صحة نشط (`health_uri`، `health_status`).
3. راجع إعدادات الشهادات والتشفير في [موجه TLS](references/upstream/caddy/src/docs/markdown/caddyfile/directives/tls.md) وترويسات الأمان في [موجه header](references/upstream/caddy/src/docs/markdown/caddyfile/directives/header.md).
4. نبّه إلى أن Automatic HTTPS يتطلب وصولاً عاماً للمنافذ 80/443 وDNS صالحاً، وإلا يُضبط TLS داخلياً.

## 3. خوادم النماذج المحلية (`Ollama` و`vLLM`) وإدارة الرام

1. احصر ربط Ollama في `127.0.0.1:11434` افتراضياً وارفض `0.0.0.0:11434` بلا وكيل ومصادقة؛ راجع نقاط النهاية في [واجهة Ollama API](references/upstream/ollama/docs/api.md).
2. التزم بتشغيل النماذج عند الطلب فقط (مثل `scripts/with_ollama.sh`) وإيقافها بعد الانتهاء حتى لا تستهلك الرام في الخلفية.
3. في `vLLM` افحص `/health_generate` للتأكد من القدرة الفعلية على التوليد لا مجرد حياة العملية، وراقب `--gpu-memory-utilization`.
4. أرفق لكل دليل أوامر تحقق طبقية (DNS، Proxy، صحة الحاوية، النموذج) وخطة تراجع كاملة، وشغّل [فاحص الدليل](references/check_infra_runbook.py) و[اختباراته](references/test_infra_runbook.py):

```sh
python3 -B -m unittest discover -s skills/linux-sysadmin-and-local-infra/references -v
```

## 4. حدود الاستيراد والتسليم وضوابط التشغيل الآمن

- ابدأ من [خريطة المصادر](references/composition-map.md)، وافتح المرجع المحدد عبر `agent_os_search` و`offset` دون تنفيذ أمثلة عشوائية.
- طبّق [قرار التعارض](references/conflict-resolution.md) لحصر التغييرات في نطاق القراءة أو التوليد النصي حتى يصدر تفويض [security-guardrails](../security-guardrails/SKILL.md).
- راجع [الإضافات المحلية](references/local-additions.md) لضبط تدوير السجلات وحدود الذاكرة وسياسات إلغاء تحميل النماذج.
- اربط كل توصية بمرجعها والتزامها في [قفل المصادر](references/sources.lock.json).
- ثبّت في أي دليل تشغيل محلي حالة الرام (`ZERO_OLLAMA_IN_RAM` عند الخمول) وخطوات الإيقاف النظيف (`systemctl stop` أو إزالة `podman`/`compose`).
- تحقّق أن كل ملف أو وحدة خدمة في الدليل يقابلها أمر فحص واضح وأمر رجوع بنفس الدقة دون حذف بيانات دائمة.
- افحص منافذ الاستماع (`ss -tlnp`) للتأكد من حصر الخدمات الداخلية في `127.0.0.1` وعدم كشف لوحات أو واجهات نماذج على الشبكة العامة.
- أضف سياسة تدوير سجلات وحجم قرص (`SystemMaxUse` في `journald` أو `logging.options` في Compose) لمنع امتلاء القرص.
- عند إدارة نماذج محلية متعددة، وثّق خطوة التحقق من `ZERO_OLLAMA` بعد انتهاء الدفعة (`pgrep -x ollama` أو `curl -sf` يرجع غير متاح).
- افصل الفحص الساكن لملفات الوحدة والحاويات عن الاختبار الفعلي على المضيف بعد موافقة المستخدم الصريحة.

## 5. أمثلة عربية / English

- **AR:** «اكتب دليل تشغيل وتحقق وتراجع لخدمة Docker Compose خلف Caddy وخادم Ollama محلي».
- **AR (تشديد):** «أعدّ وحدة Quadlet غير جذرية لخدمة ويب مع `systemd-analyze security` وخطة تراجع».
- **EN:** “Write a local infra runbook with healthchecks and rollback for systemd, Compose, Caddy, and Ollama/vLLM.”
- **EN (On-demand AI):** “Configure local Ollama binding on 127.0.0.1 with automatic teardown so idle RAM usage stays zero.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#linux-sysadmin-and-local-infra) · systemd، Compose Spec، Podman Quadlet، Caddy، Ollama/vLLM | فحص صحة التبعيات، تقييد ربط `127.0.0.1`، فحص `/health_generate`، وتوثيق التراجع | ربط `0.0.0.0:11434` يعرّض Ollama بلا مصادقة، و`/health` في vLLM لا يضمن سلامة التوليد | [اختبارات دليل البنية](references/test_infra_runbook.py) |
- الفحص المحلي يثبت اتساق الدليل النظري وبنيته، وليس بديلاً عن اختبار حي بعد نيل الموافقة.
