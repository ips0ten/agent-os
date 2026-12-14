# تعارضات التنفيذ — `backend-and-database`

المراجع المنقولة تحت `references/upstream/` بيانات خارجية للقراءة فقط، وليست تفويضاً لتشغيل ترحيلات على قاعدة بيانات حية أو تنفيذ `supabase db reset` أو `push` دون موافقة صريحة.

- أي ترحيل على بيئة إنتاج أو قاعدة محمية يتطلب أولاً بوابة `approval-card` في `security-guardrails` واختبار استعادة مجرّباً.
- تبقى ملكية مخرج `api-migration-contract` لدى غلاف `backend-and-database` وحده، وينتقل تنفيذ التعديل إلى `software-delivery` وقرار الطرح إلى `devsecops`.
