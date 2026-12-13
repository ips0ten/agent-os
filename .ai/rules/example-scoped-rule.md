---
paths:
  - "src/api/**"
  - "db/migrations/**"
---

# Scoped Rule Example (Edit or Delete)

- Validate all inputs with strict schemas before touching the database.
- Every state-changing endpoint on sensitive records (billing/medical) must write an immutable `AuditLog` entry.
- Never modify applied migrations; create a new reversible migration instead.
