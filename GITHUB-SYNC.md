# مزامنة Agent OS

المصدر هو `~/agent-os` والوجهة العامة هي `https://github.com/ips0ten/agent-os` على `main`. يفحص مؤقت المستخدم التغييرات كل دقيقة أثناء تشغيل مدير خدمات المستخدم، ويجمع التعديلات المستقرة لخمس ثوانٍ في commit واحد. لا يسحب تغييرات GitHub ولا يستخدم force push. عند اختلاف التاريخ يجب مراجعة الفرعين يدويًا. عند انقطاع الشبكة تبقى التغييرات محلية ويعاد رفعها لاحقًا.

يعمل المؤقت على `main` فقط ويتوقف عند وجود تغييرات مرحّلة يدويًا. يضيف تعديلات الملفات المتتبعة فقط باستثناء `.ai` و`legacy` و`.github`، ولا يضيف ملفات جديدة تلقائيًا. تُرفع الـ commits اليدوية على `main` بمحتوياتها بعد الفحص. استخدم فرعًا منفصلًا وPR للملفات الجديدة. لا تعتمد على فحص الأسرار لمنع نشر معلومات شخصية. لا تضع الأسرار أو ملفات العملاء في المشروع: الفحص محدود بالأنماط ولا يضمن اكتشاف كل سر أو محتوى الأرشيفات. استُبعدت بيئة التشغيل والفهارس المؤقتة ونسخ الذاكرة والإعدادات الاحتياطية وفق `.gitignore`. لا يتزامن أي تعديل خارج مجلد المشروع.

- حالة المؤقت: `systemctl --user status agent-os-sync.timer`
- سجل الرفع: `journalctl --user -u agent-os-sync.service -n 20`
- الإيقاف: `systemctl --user disable --now agent-os-sync.timer`؛ انتظر انتهاء أي عملية رفع جارية قبل تعديل السجل.
- الاستئناف: `systemctl --user enable --now agent-os-sync.timer`
- التراجع عن تعديل منشور: أوقف المؤقت، راجع `git show COMMIT` ثم استخدم `git revert COMMIT` واستأنف المزامنة. لا يمحو ذلك أسرارًا منشورة من التاريخ.

## تثبيت المؤقت على جهاز المستخدم بعد مراجعة الملفات

يتطلب `gh` مسجلاً بحساب `ips0ten` في `GH_CONFIG_DIR=$HOME/.config/gh-agent-os`، وGit بهوية محلية، ومستودعًا مستنسخًا بوجهة HTTPS. لا تحفظ بيانات الدخول في المشروع. تُنسخ أداة المزامنة خارج المشروع حتى لا يغيّر تعديل عابر الملف الذي ينفذه المؤقت. أعد التثبيت بعد مراجعة أي تغيير في أداة المزامنة نفسها.

```bash
cd ~/agent-os
install -Dm700 scripts/github-sync.py ~/.local/lib/agent-os/github-sync.py
install -m600 scripts/gitleaks.toml ~/.local/lib/agent-os/gitleaks.toml
install -m700 "$(command -v gitleaks)" ~/.local/lib/agent-os/gitleaks
mkdir -p ~/.config/systemd/user
install -m600 scripts/agent-os-sync.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now agent-os-sync.timer
```
