"""يفحص حزمة Agent OS V2 دون شبكة أو إعداد حساب."""
import json
import re
import sys
import tomllib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from urllib.parse import unquote

from handoff import HOSTS, ROLES, packet, profiles as load_profiles
from route import ROOT, choose_route
from upstream import verify as verify_upstream

MERGE_EVIDENCE_SKILLS = {
    "software-delivery",
    "devsecops",
    "defensive-review",
    "bounded-workflows",
    "workflow-automation",
    "browser-testing",
    "frontend-design",
    "video-production",
    "blender-production",
    "web-3d",
    "character-pipeline",
    "audio-post",
    "game-development",
    "product-strategy",
    "marketing-content",
    "seo",
    "course-design",
    "finance-operations",
    "sales-proposals",
    "contract-review",
    "market-research",
    "scientific-research",
    "data-engineering",
    "ml-evaluation",
    "localization",
    "project-operations",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_properties(entries):
    result = {}
    for key, value in entries:
        require(key not in result, f"معرّف مخرج مكرر {key}")
        result[key] = value
    return result


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def check_index_description_budget(index):
    """Count visible description words; links contribute labels, not paths."""
    for line_number, line in enumerate(index.splitlines(), 1):
        if not line.startswith("| `"):
            continue
        columns = line.split("|")
        require(len(columns) >= 3, f"صف فهرس غير صالح في السطر {line_number}")
        description = columns[2].strip()
        description = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", description)
        require(
            len(description.split()) <= 35,
            f"وصف مهارة يتجاوز 35 كلمة في السطر {line_number}",
        )


def check_card(data, owner):
    """الترويسة المحلية تستخدم حقول YAML أحادية السطر، ولا نقتطع النص عند التجاوز."""
    header, end, _ = data[4:].partition('\n---\n')
    require(data.startswith('---\n') and end, f'ترويسة غير مكتملة: {owner}')
    fields = {}
    for line in header.splitlines():
        key, sep, value = line.partition(': ')
        require(sep and re.fullmatch('[a-z-]+', key) and key not in fields,
                f'حقل مكرر أو غير صالح: {owner}/{key}')
        fields[key] = value.strip()
    description = fields.get('description','')
    require(fields.get('name') == owner and 1 <= len(description) <= 1024,
            f'اسم أو وصف غير صالح (1–1024 محرفًا): {owner}')
    require(fields.get('disable-model-invocation','false') in ('true','false'),
            f'قيمة disable-model-invocation غير منطقية: {owner}')
    require(fields.get('composition') == 'upstream-first', f'تركيب غير معتمد: {owner}')


def check_inventory(owners):
    index = read("INDEX.md")
    check_index_description_budget(index)
    require(len(owners)==51, 'يلزم 51 مالكًا')
    require(set(json.loads(read('config/decision-forks.json'),object_pairs_hook=unique_properties))==set(owners.values()), 'قرارات الفروع غير مطابقة')
    skills = ROOT.glob("skills/*/SKILL.md")
    by_name = {skill.parent.name: skill for skill in skills}
    require(set(owners.values()) == set(by_name), "الفهرس والمهارات المثبتة مختلفان")
    require(len(set(owners.values())) == len(owners), "تحتاج كل مهارة إلى مخرج رئيسي واحد")
    for output, owner in owners.items():
        path = f"skills/{owner}/SKILL.md"
        row = rf"^\| `{re.escape(output)}` \| \[{re.escape(owner)}\]\({re.escape(path)}\)"
        require(len(re.findall(row, index, re.M)) == 1, f"صف فهرس غير فريد {output}")
        data = read(path)
        refs = by_name[owner].parent/'references'
        check_card(data,owner)
        for required in ('upstream','sources.lock.json','composition-map.md','local-additions.md','conflict-resolution.md'):
            require((refs/required).exists(),f'مرجع ناقص: {owner}/{required}')
        verify_upstream(refs)
        require(60 <= len(data.splitlines()) <= 120, f'غلاف {owner} خارج نطاق 60–120 سطرًا')
        require(f"`{output}`" in data, f"معرّف المخرج غائب عن {owner}")
    for skill in sorted(MERGE_EVIDENCE_SKILLS):
        path = by_name[skill]
        body = path.read_text(encoding="utf-8")
        heading = "## Merged Sources & Blind-Spots Added"
        require(body.count(f"\n{heading}\n") == 1, f"قسم دمج غير مكتمل في {skill}")
        sources = body.split(heading, 1)[1].split("\n## ", 1)[0]
        require(
            re.search(r"\]\([^)]*\.ai/skill-audit/batch-[1-8][^)]*\.md(?:#[^)]*)?\)", sources),
            f"إحالة التدقيق غائبة عن قسم دمج {skill}",
        )
    agent_names = {file.stem for file in ROOT.glob("agents/*.md")}
    require(
        agent_names == {"orchestrator", "scout", "builder", "verifier", "growth", "optimizer"},
        "تعريفات الأدوار ناقصة أو غير متوقعة",
    )


def check_profiles():
    profiles = load_profiles(ROOT)
    for host in HOSTS:
        for role in ROLES:
            request = packet(ROOT, host, role, profiles)
            for field in ('role_file', 'context_template', 'handoff_template'):
                require((ROOT / request[field]).is_file(), f"ملف تسليم غائب: {request[field]}")
    native_names = {p.stem for p in ROOT.glob(".codex/agents/*.toml")}
    require(native_names == {"agent-os-v2-fast", "agent-os-v2-deep"}, "ملفات Codex غير متطابقة")
    for tier, mapping in profiles.items():
        model = mapping["model"]
        effort = mapping["model_reasoning_effort"]
        name = mapping["agent"]
        require(name == f"agent-os-v2-{tier}" and bool(model and effort), f"ملف Codex ناقص {tier}")
        native = tomllib.loads(read(f".codex/agents/{name}.toml"))
        require(
            (native["name"], native["model"], native["model_reasoning_effort"])
            == (name, model, effort),
            f"ربط النموذج مختلف بين الخريطة وملف Codex في {tier}",
        )
        require(bool(native["description"] and native["developer_instructions"]), f"تعريف ناقص {tier}")


def check_examples(owners):
    cases = (
        ("مرحبا", None, "fast", None),
        ("أهلًا!", None, "fast", None),
        ("Hello!", None, "fast", None),
        ("Hi, fix it", None, "deep", None),
        ("مرحبا، كمل", None, "deep", None),
        ("كمل", None, "deep", None),
        ("Deploy", None, "deep", None),
        ("نفذ بدون أن تسألني", None, "deep", None),
        ("مرحبا", "project-specification", "deep", "spec-and-critique"),
        ("شخّص سبب العطل", "root-cause-report", "deep", "systematic-debugging"),
        ("Verify the release", "evidence-report", "deep", "verification-before-completion"),
        ("توثيق جلسة العمل", "project-handoff", "deep", "structured-memory"),
        ("أعطني مصادر قابلة للتتبع", "source-brief", "deep", "deep-research"),
        ("اعمل بطاقة الموافقة", "approval-card", "deep", "security-guardrails"),
        ("أصلح حفظ النموذج", "software-change", "deep", "software-delivery"),
        ("Explain the form failure", "root-cause-report", "deep", "systematic-debugging"),
        ("راجع جاهزية نشر النسخة", "release-readiness", "deep", "devsecops"),
        ("Review the permission impact of this diff", "defensive-impact-review", "deep", "defensive-review"),
        ("حدّد ميزانية الحلقة وشرط توقفها", "bounded-run-plan", "deep", "bounded-workflows"),
        ("Design processing for duplicate order events", "event-workflow", "deep", "workflow-automation"),
        ("اختبر رحلة التسجيل في متصفح معزول", "browser-journey-evidence", "deep", "browser-testing"),
        ("Test the signup journey in a browser", "browser-journey-evidence", "deep", "browser-testing"),
        ("صمّم واجهة متجاوبة لعارض المنتج", "interface-design", "deep", "frontend-design"),
        ("Design the product viewer's control panel", "interface-design", "deep", "frontend-design"),
        ("سلّم الإعلان النهائي بالصوت والترجمة", "video-master", "deep", "video-production"),
        ("Cut the rendered shots into a captioned master", "video-master", "deep", "video-production"),
        ("صيّر لقطة المنتج من مشهد Blender", "rendered-shot", "deep", "blender-production"),
        ("Render a turntable shot for the edit", "rendered-shot", "deep", "blender-production"),
        ("سلّم مشهد المنتج ليديره الزائر باللمس", "web-scene", "deep", "web-3d"),
        ("Deliver an interactive 3D product viewer", "web-scene", "deep", "web-3d"),
        ("جهّز الشخصية بهيكل وأوزان للمحرك", "rigged-character", "deep", "character-pipeline"),
        ("Deliver the rigged actor, not its rendered shot", "rigged-character", "deep", "character-pipeline"),
        ("سلّم مزيج الإعلان الصوتي منفصلًا عن الصورة", "audio-master", "deep", "audio-post"),
        ("Mix dialogue and music to a standalone master", "audio-master", "deep", "audio-post"),
        ("اصنع جولة لعب تنتهي بالفوز ويمكن إعادتها", "playable-loop", "deep", "game-development"),
        ("Turn the character demo into a playable round", "playable-loop", "deep", "game-development"),
        ("اقترح مهارة من المصدر المرفق دون تطبيق", "external-skill-proposal", "deep", "skill-radar"),
        ("Propose a skill correction based on this failed check", "internal-skill-proposal", "deep", "skill-retro"),
        ("كيّف المادة المعتمدة للريلز وشورتس وحدد مقياس كل منصة", "social-platform-growth-plan", "deep", "social-media"),
        ("Write a bilingual campaign from scratch", "campaign-content-pack", "deep", "marketing-content"),
        ("اختر رهان المنتج واكتب PRD بمعيار تجربة", "product-bet-prd", "deep", "product-strategy"),
        ("Choose the product bet and write an acceptance-ready PRD", "product-bet-prd", "deep", "product-strategy"),
        ("حوّل الدليل إلى حملة محتوى عربية وإنجليزية", "campaign-content-pack", "deep", "marketing-content"),
        ("Repurpose this guide into an Arabic and English campaign", "campaign-content-pack", "deep", "marketing-content"),
        ("دقق canonical وhreflang والصفحات اليتيمة", "organic-visibility-audit", "deep", "seo"),
        ("Audit canonical, hreflang, and orphan pages", "organic-visibility-audit", "deep", "seo"),
        ("صمم منهجاً بأهداف تعلم وتقييم", "training-curriculum", "deep", "course-design"),
        ("Design a curriculum with observable outcomes and assessment", "training-curriculum", "deep", "course-design"),
        ("احسب التدفق النقدي ونقطة التعادل لثلاثة سيناريوهات", "financial-operations-model", "deep", "finance-operations"),
        ("Model cash flow and break-even across three scenarios", "financial-operations-model", "deep", "finance-operations"),
        ("اكتب عرضاً تجارياً بمراحل ودفعات قبول", "commercial-proposal", "deep", "sales-proposals"),
        ("Draft a commercial proposal with milestone payments", "commercial-proposal", "deep", "sales-proposals"),
        ("افحص مخاطر العقد وأحل التفسير لمحامٍ", "contract-risk-memo", "deep", "contract-review"),
        ("Flag contract risks and route interpretation to counsel", "contract-risk-memo", "deep", "contract-review"),
        ("قارن السوق بمصادر مؤرخة واعتراضات", "market-evidence-report", "deep", "market-research"),
        ("Compare market alternatives using dated evidence", "market-evidence-report", "deep", "market-research"),
        ("أنشئ مراجعة منهجية قابلة لإعادة الإنتاج", "systematic-review-protocol", "deep", "scientific-research"),
        ("Build a reproducible systematic review protocol", "systematic-review-protocol", "deep", "scientific-research"),
        ("وثق خط البيانات ووحدة الصف واختبارات الجودة", "data-pipeline-contract", "deep", "data-engineering"),
        ("Specify the data pipeline grain, lineage, and quality tests", "data-pipeline-contract", "deep", "data-engineering"),
        ("قيّم النموذج على عينة محجوبة وافحص التسرب", "model-evaluation-report", "deep", "ml-evaluation"),
        ("Evaluate the model on held-out data and audit leakage", "model-evaluation-report", "deep", "ml-evaluation"),
        ("وائم النص العربي والإنجليزي وافحص BiDi", "bilingual-localization-pack", "deep", "localization"),
        ("Localize the AR/EN component and check mixed direction", "bilingual-localization-pack", "deep", "localization"),
        ("خطط مخرجات المشروع والمسؤولين وحد العمل والمخاطر", "project-operations-plan", "deep", "project-operations"),
        ("صمّم عقد حجوزات وخطة ترحيل قابلة للعكس", "api-migration-contract", "deep", "backend-and-database"),
        ("Design the API contract and a reversible migration", "api-migration-contract", "deep", "backend-and-database"),
        ("خطّط لتسليم تطبيق يعمل دون اتصال مع مصفوفة أجهزة", "mobile-release-plan", "deep", "mobile-development"),
        ("Plan an offline-first mobile release with device matrix", "mobile-release-plan", "deep", "mobile-development"),
        ("نسّق التقرير في Word وPDF وافحص اتجاه الجدول", "office-document", "deep", "document-suite"),
        ("Deliver the report as print-ready DOCX and PDF", "office-document", "deep", "document-suite"),
        ("Plan owned project deliverables, WIP, and risks", "project-operations-plan", "deep", "project-operations"),
        ("صمّم حدود وكيل دعم صوتي مع عقد أدوات MCP وبوابة موافقة", "agent-system-spec", "deep", "ai-agent-engineering"),
        ("Design a voice/tool agent spec with MCP contracts and checkpoints", "agent-system-spec", "deep", "ai-agent-engineering"),
        ("شخّص بطء صفحة الدفع واضبط خطة رصد OpenTelemetry وعتبات k6", "observability-perf-report", "deep", "performance-and-observability"),
        ("Diagnose checkout latency with k6 thresholds and OpenTelemetry", "observability-perf-report", "deep", "performance-and-observability"),
        ("أنشئ نظام هوية بصرية وأصول شعار وtokens ألوان وطباعة", "brand-visual-system", "deep", "brand-and-visual-design"),
        ("Create a brand visual system with DTCG tokens and SVG logos", "brand-visual-system", "deep", "brand-and-visual-design"),
        ("اكتب مذكرة تنفيذية تشرح تأجيل الإطلاق بأسلوب بشري بلا حشو", "executive-comms-draft", "deep", "human-writing-and-comms"),
        ("Draft an executive memo in plain human English without AI slop", "executive-comms-draft", "deep", "human-writing-and-comms"),
        ("صمّم خطة قياس قمع الاشتراك وتجربة A/B بمقاييس حماية وSRM", "cro-experiment-plan", "deep", "growth-cro-and-analytics"),
        ("Create a funnel analytics and A/B experiment plan with SRM checks", "cro-experiment-plan", "deep", "growth-cro-and-analytics"),
        ("ضع خطة تهيئة ودعم للعملاء الجدد لتقليل التسرب بمقاييس SLA", "onboarding-retention-plan", "deep", "customer-ops-and-onboarding"),
        ("Create a 14-day customer onboarding and SLA retention plan", "onboarding-retention-plan", "deep", "customer-ops-and-onboarding"),
        ("اضغط سياق هذه الجلسة الطويلة وأعدّ حزمة تسليم للوكيل التالي", "session-handoff-bundle", "deep", "context-and-session-ops"),
        ("Compact this long session into a portable handoff bundle", "session-handoff-bundle", "deep", "context-and-session-ops"),
        ("اكتب دليل تشغيل وتحقق وتراجع لخدمة Compose خلف Caddy وOllama", "local-infra-runbook", "deep", "linux-sysadmin-and-local-infra"),
        ("Write a local infra runbook with healthchecks and rollback", "local-infra-runbook", "deep", "linux-sysadmin-and-local-infra"),
        ("خطة بنية سحابية", "cloud-infrastructure-plan", "deep", "cloud-and-iac"),
        ("Review this IaC plan", "cloud-infrastructure-plan", "deep", "cloud-and-iac"),
        ("حلّل مؤشرات الأعمال", "analytics-bi-report", "deep", "data-analytics-and-bi"),
        ("Reconcile BI metrics", "analytics-bi-report", "deep", "data-analytics-and-bi"),
        ("اختبر تكامل واجهة الدفع", "api-integration-evidence", "deep", "api-and-integration-testing"),
        ("Test this API contract", "api-integration-evidence", "deep", "api-and-integration-testing"),
        ("قيّم أثر الخصوصية", "privacy-compliance-assessment", "deep", "privacy-and-compliance"),
        ("Assess privacy risk", "privacy-compliance-assessment", "deep", "privacy-and-compliance"),
        ("اكتب برومبت فيديو", "prompt-eval-package", "deep", "prompt-engineering"),
        ("Design a prompt eval suite", "prompt-eval-package", "deep", "prompt-engineering"),
    )
    for message, output, tier, owner in cases:
        result = choose_route(message, output, owners)
        require(result == {"tier": tier, "owner": owner}, f"مسار غير متوقع للمدخل {message}")
    return len(cases)


def check_local_links():
    documents = [
        *ROOT.glob("*.md"),
        *ROOT.glob("templates/*.md"),
        *ROOT.glob("playbooks/*.md"),
        *ROOT.glob("agents/*.md"),
        # روابط الوثائق الخارجية نسبية إلى موقع الناشر، وتخضع الملفات لقفل verify_upstream.
        *(p for p in ROOT.glob('skills/**/*.md') if p.relative_to(ROOT).parts[2:4] != ('references','upstream')),
        ROOT / ".ai/rag-audit/BLUEPRINT.md",
        ROOT / ".ai/skill-audit/MASTER-PLAN.md",
    ]
    total = 0
    for document in documents:
        body = document.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if link.startswith(("https://", "http://", "#")):
                continue
            target = (document.parent / unquote(link.split("#", 1)[0])).resolve()
            # الخطة المؤرشفة تصف الاسم وقت كتابتها؛ افحص وجهة الترحيل لهذه الإحالة فقط.
            if document == ROOT / '.ai/skill-audit/MASTER-PLAN.md' and link == '../../config/model-tiers.toml':
                target = ROOT / 'config/model-tiers.yaml'
            require(target.is_relative_to(ROOT) and target.exists(), f"إحالة معطلة {document.name} → {link}")
            total += 1
    return total


def check_kv_cache_and_triggers(root=ROOT):
    triggers = json.loads((root / "config/tool-triggers.json").read_text(encoding="utf-8"))
    require(triggers.get("schema_version") == "1.0", "إصدار tool-triggers.json غير مدعوم")
    kv = triggers.get("kv_cache_discipline") or {}
    require(kv.get("forbid_dynamic_timestamps_in_prefix") is True, "يجب تفعيل منع الطوابع الزمنية في المقدمة")
    ts_re = re.compile(r"\b202\d-\d{2}-\d{2}\b|\b\d{2}:\d{2}:\d{2}\b")
    for prefix_file in kv.get("stable_prefix") or []:
        head = "\n".join((root / prefix_file).read_text(encoding="utf-8").splitlines()[:10])
        require(not ts_re.search(head), f"طابع زمني متغير في مقدمة {prefix_file}")


def check_rag_config(root=ROOT):
    cfg = tomllib.loads((root / "config/rag.toml").read_text(encoding="utf-8"))
    require(cfg["modes"]["fast"] == "hybrid", "وضع fast في rag.toml يجب أن يكون hybrid")
    require(cfg["modes"]["deep"] == "mix", "وضع deep في rag.toml يجب أن يكون mix")
    require((root / "contracts/query_expert_graph.schema.json").is_file(), "عقد query_expert_graph مفقود")
    require(cfg['embeddings']['primary_candidate']=='qwen3-embedding:0.6b','النموذج الافتراضي غير متوافق')
    registry=json.loads((root/'config/domains.json').read_text(),object_pairs_hook=unique_properties)
    routes=json.loads((root/'config/routes.json').read_text())
    require(set(registry['skills'])==set(routes.values()),'مهارة بلا مجال أو مجال بلا مهارة')
    domains=set(registry['skills'].values()) | set(registry['additional'])
    require(set(registry['aliases'].values())<=domains,'اسم بديل بلا مجال')
    schema=json.loads((root/'contracts/query_expert_graph.schema.json').read_text())['$defs']
    require(set(schema['Input']['properties']['domain_hint']['enum'])==domains==set(schema['Output']['properties']['domains']['items']['enum']),'اختلاف عقد المجالات عن السجل')
    known=domains|set(registry['skills'])|set(registry['aliases'])
    for path in (root/'rag/corpus').glob('*-staging.jsonl'):
        for line in path.read_text().splitlines():
            require(json.loads(line)['domain'] in known,f'مجال غير مسجل: {path.name}')


def check_coverage_catalog(owners, root=ROOT):
    catalog = json.loads((root / "coverage/catalog.json").read_text(encoding="utf-8"))
    valid_skills = set(owners.values())
    require(len(catalog.get("domains") or []) >= 6, "خريطة التغطية ناقصة")
    for domain in catalog["domains"]:
        owner = domain.get("closest_owner")
        require(owner is None or owner in valid_skills, f"مالك غير مسجل في catalog.json: {owner}")


def check_ai_memory(root=ROOT):
    require((root / ".ai/STATE.md").is_file(), "ملف .ai/STATE.md مفقود")
    require((root / ".ai/SPEC.md").is_file(), "ملف .ai/SPEC.md مفقود")
    notes_path = root / ".ai/memory/notes.jsonl"
    if notes_path.is_file():
        sys.path.insert(0, str(root / "skills/structured-memory/references"))
        from temporal_memory import _check_cycles, load_notes

        _check_cycles(load_notes(notes_path))


def main():
    import argparse
    import docs_sync
    parser=argparse.ArgumentParser()
    parser.add_argument('--check-docs',action='store_true',help='تحقق من docs/index.html وفصول https://ips0ten.github.io/agent-os/ حتى خارج Git')
    parser.add_argument('--check-hosts',action='store_true',help='افحص إعدادات المضيفين المثبتين واتصالهم المحلي')
    args=parser.parse_args()
    try:
        owners = json.loads(read("config/routes.json"), object_pairs_hook=unique_properties)
        check_inventory(owners)
        check_profiles()
        examples = check_examples(owners)
        links = check_local_links()
        check_kv_cache_and_triggers()
        domains=json.loads(read('config/domains.json'))['skills']
        require(set(domains)==set(owners.values()),'المجالات لا تطابق الملاك')
        check_coverage_catalog(owners)
        check_ai_memory()
        standalone=not args.check_docs and not (ROOT.parent/'.git').exists() and not (ROOT.parent/'scripts/sync_docs.py').exists()
        docs_sync.sync(check=True,standalone=standalone)
        if args.check_hosts:
            import probe_hosts
            probe_hosts.main()
    except (ValueError, KeyError, OSError) as error:
        print(f"فشل التحقق — {error}", file=sys.stderr)
        return 1
    print(f"نجح التحقق — {len(owners)} ملاك مخرجات فريدون، {examples} حالة توجيه، {links} إحالة، وملفا Codex وعقدا تسليم محليان.")
    return 0


if __name__ == "__main__":
    import os
    import time
    session=os.getenv('AGENT_OS_SESSION')
    if session:
        import telemetry
        start=time.monotonic()
        telemetry.record(session,'tool:check','start',0)
    code=1
    try:
        code=main()
    finally:
        if session:
            telemetry.record(session,'tool:check','error' if code else 'ok',(time.monotonic()-start)*1000)
    raise SystemExit(code)
