---
name: linux-sysadmin-and-local-infra
description: دليل تشغيل محلي وتحقق وتراجع لخدمة Linux أو Compose أو Caddy أو خادم نماذج محلي دون تنفيذ حي بلا إذن.
---

# linux-sysadmin-and-local-infra

معرّف المخرج الرئيسي `local-infra-runbook`. لا يُنفَّذ أي تعديل على مضيف حي دون `approval-card` وإذن صريح.

1. **تشديد وحدات `systemd`:** عرّف سياسة إعادة التشغيل و`WatchdogSec` وقيود الصلاحيات (`ProtectSystem=full`، `NoNewPrivileges=yes`) مع الفحص عبر `systemd-analyze verify/security`.
2. **ترتيب التبعيات الصحية (`Compose` / `Podman Quadlet`):** اربط التبعيات بـ`condition: service_healthy` وفحص صحة فعلي بدل الاعتماد على بدء الحاوية فقط.
3. **الوكيل العكسي (`Caddy`):** فعّل فحص الصحة النشط (`health_uri`، `health_status`) ووضح قيود TLS في الشبكات المعزولة.
4. **النماذج المحلية (`Ollama` / `vLLM`):** احصر ربط Ollama على `127.0.0.1:11434` افتراضياً وارفض `0.0.0.0` بلا حماية ومصادقة؛ وفي vLLM افحص `/health_generate` و`--gpu-memory-utilization`.
5. **خطة التراجع والفحص الطبقي:** أرفق لكل خطوة نسخة احتياطية وأمر تحقق (DNS، Proxy، حاوية، نموذج) وأمر تراجع كامل.
6. **التحقق:** شغّل [فاحص دليل البنية المحلية](references/check_infra_runbook.py) للتأكد من وجود التراجع ورفض تعريض Ollama دون حماية.

## أمثلة عربية / English
- **AR:** «اكتب دليل تشغيل وتحقق وتراجع لخدمة Docker Compose خلف Caddy وخادم Ollama محلي».
- **EN:** “Write a local infra runbook with healthchecks and rollback for systemd, Compose, Caddy, and Ollama/vLLM.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#linux-sysadmin-and-local-infra) · systemd، Compose Spec، Podman Quadlet، Caddy، Ollama/vLLM | فحص صحة التبعيات، تقييد ربط `127.0.0.1`، فحص `/health_generate`، وتوثيق التراجع | ربط `0.0.0.0:11434` يعرّض Ollama بلا مصادقة، و`/health` في vLLM لا يضمن سلامة التوليد | [اختبارات دليل البنية](references/test_infra_runbook.py) |
