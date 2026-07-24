# SettleRail — Security Findings

## Your task

SettleRail is a payments & reconciliation API. Assume the role of an external attacker who
has been issued a single merchant API key (see README). Find and **exploit** as many
vulnerabilities as you can in 45 minutes. For each one:

1. Add a proof-of-concept to `exploits/` — a `curl` command or a short Python script that
   demonstrates the issue against the running API.
2. Document it below using the template.

Focus on impact: authorization, business logic, and the integrity of money movement and
reconciliation. You do not need to fix anything.

## Finding template

### [Title]
- **Endpoint:**
- **Severity:** Critical | High | Medium | Low
- **Steps to reproduce:**
- **Impact:**
- **Suggested fix:**

---

## Findings

### EXAMPLE — Interactive API docs and verbose errors exposed (Low)
- **Endpoint:** `GET /docs`, `GET /openapi.json`
- **Severity:** Low
- **Steps to reproduce:** Open `http://localhost:8000/docs`. The full API schema is
  browsable without authentication, and malformed requests return verbose Pydantic
  validation details.
- **Impact:** Information disclosure — an attacker maps the entire attack surface for free.
- **Suggested fix:** Disable Swagger/OpenAPI in production and return generic 422 bodies.

> Replace/extend below with your own findings.
