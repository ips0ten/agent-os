# أرشيف التخصيص السابق (Legacy)

هذا المجلد يحفظ التخصيص السابق بعد إزالته من التفعيل العالمي، حتى تبقى المهارات المتخصصة قابلة للاستخدام عند الحاجة.

## المهارات القديمة

- `skills/` — المهارات التي كانت في `~/.config/opencode/skills` و`~/.agents/skills` (مهارات delegate، 3D، vault، وأدوات مساعدة).
- مهارات `superpowers` ما زالت محفوظة في `~/.local/share/opencode-skill-pack/superpowers/skills` لكنها غير مفعّلة.

لعرض المتاح:

```bash
~/agent-os/scripts/use-legacy-skill.sh --list
```

لتفعيل مهارة داخل مشروع متخصص فقط (مثال مشروع فيديو 3D):

```bash
~/agent-os/scripts/use-legacy-skill.sh 3d-animator /path/to/video-project
```

يقوم السكربت بإنشاء رابط رمزي داخل `.opencode/skills/` في المشروع، فلا تعود المهارة عامة أو تلقائية.

## الوكلاء القديمة

- `opencode-agents/` — 37 وكيلاً من حزمة agency كانوا في `~/.config/opencode/agents`.
- `codex-agents/` — 5 وكلاء TOML كانوا في `~/.codex/agents`.
- `plugins/superpowers.js` — رابط إضافة superpowers بعد إزالته من مجلد الإضافات النشط.
- `config-backups/` — نسخ إعدادات قديمة (`oh-my-opencode.json`، نسخ `opencode.json`، نسخة `opencode-mem.jsonc`).
- `agents-skill-lock.json` — قفل مهارات `~/.agents` القديم.

لاستعادة وكيل قديم، انسخه إلى `~/.config/opencode/agents/` وأضف `mode: subagent` إلى frontmatter إن لم يكن موجوداً.

## الذاكرة القديمة (لم تُمس)

- `~/.opencode-mem/data` — ذاكرة opencode-mem.
- `~/.config/opencode/tower/memory` — ذاكرة tower.
- `~/.local/share/opencode/opencode.db` — جلسات OpenCode.
- نسخة احتياطية للذاكرة: `memory-backup-*.tar.gz` في هذا المجلد.
