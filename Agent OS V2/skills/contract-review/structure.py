from pathlib import Path

skill = Path(__file__).with_name("SKILL.md").read_text()
required = [
    "contract-risk-memo", "عربي:", "English:", "حالة قريبة:",
    "الملكية الفكرية", "السرية", "المسؤولية", "الإنهاء", "القانون الواجب التطبيق",
    "FAR 37.602", "محامٍ مؤهل", "لا تصدر حكم نفاذ", "ولا توقّع",
    "1) «تنتقل جميع الأعمال", "2) «يحافظ المزود", "5) «يطبق القانون المعمول به»",
]
missing = [part for part in required if part not in skill]
if missing:
    raise ValueError(f"نواقص بنية المهارة: {missing}")
if "غموض نطاق/توقيت الملكية" not in skill or "تحديد القانون/الاختصاص" not in skill:
    raise ValueError("نقص في بنية المثال")
print("PASS فحص بنية وصف المهارة فقط")
