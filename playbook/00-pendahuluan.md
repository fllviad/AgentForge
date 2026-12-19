<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# ENGINEERING KNOWLEDGE BASE & UNIVERSAL SOFTWARE ENGINEERING PLAYBOOK
## Master Engineering Standard, Vibecoding Governance & Enterprise Multi-Agent Reference (Unified Edition)

**Version:** 4.0 (ver.claude) — penerus langsung v3.5 (Master Combined ver.gemini)  
**Consolidation of:** GPT Baseline (v2.0), DeepSeek Rigorous Standards (v3.0), Gemini Vibecoding Architecture (DevAgentCore 1.7), dan audit + perluasan Claude (AgentForge 1.0 ver.claude)  
**Document type:** Master engineering standard, enterprise architecture guide, and AI-agent operating protocol  
**Scope:** Product discovery, system design, development, security, testing, deployment, operations, maintenance, multi-agent vibecoding orchestration, dan keamanan agent coding itu sendiri  
**Applies to:** Web, mobile, desktop, API, SaaS, internal tools, data systems, and AI-enabled / agentic applications  
**Verified against:** OWASP Top 10 2025, OWASP ASVS 5.0.0 (May 2025), OWASP API Security Top 10 2023, OWASP Top 10 for LLM Applications 2025, **OWASP Top 10 for Agentic Applications 2026 (Dec 2025)**, NIST CSF 2.0 (Feb 2024), NIST SSDF SP 800-218 v1.1, **NIST SP 800-63B-4 (Aug 2025)**, ISO/IEC 27001:2022, ISO/IEC 25010:2023, WCAG 2.2 AA (W3C Rec Okt 2023; edisi diperbarui Des 2024), SLSA v1.2 (Nov 2025), PCI DSS v4.0.1 (Jun 2024), UU No. 27/2022 (UU PDP - Berlaku Penuh) + PP 33/2026 (diundangkan 16 Jul 2026, berlaku 16 Jan 2027), RFC 9106 (Argon2id), OpenTelemetry v1.35+, **dokumentasi resmi Claude Code (memory, settings, hooks, subagents, skills; dicek 2026-11-23)**, DevAgentCore 1.7 → 1.8 (ver.claude).  
**Verification date:** 2026-11-23 (tambahan praktik dari katalog dan dua bahan unggahan komunitas: 2026-11-24)  
**Next mandatory review:** 2027-05-23 (lebih cepat bila PP 33/2026 mulai berlaku 16 Jan 2027 dan Lembaga PDP mengeluarkan peraturan teknis)  
**Pasangan implementasi:** folder kit AgentForge (versi di `.agentforge-version`; saat ini 1.1). Peta penerapan tiap blok ada di BLOCK AO.  
**Pembagian dengan `RESOURCES.md` (sejak 2026-11-24):** `RESOURCES.md` hanya katalog skill, plugin, MCP, rules, dan alat agen. Checklist, tips, konsep, istilah, dan prompt ada di playbook ini: D.7, E.4, I.7 sampai I.10, J.4, L.3, M.3, R.3, AD.3, AF.6 sampai AF.10, AI.4, AK.6, AL.4. Sejak 1.5.0 katalog pustaka UI (D.8), alat keamanan (I.11), stack dan layanan (L.4), alat SEO (R.3.7), dan panel deploy (AI.4) juga di sini. Nomor sumber "IG #n" dan "B2-#n" merujuk indeks unggahan di arsip pemelihara kit (tidak ikut kit).  

---

# TABLE OF CONTENTS

- [PART 1 — SOFTWARE ENGINEERING PLAYBOOK v4.0 ver.claude (MASTER STANDARD)](#part-1--software-engineering-playbook-v40-verclaude-master-standard)
  - [BLOCK 0: PURPOSE, SCOPE, AND HOW TO USE THIS DOCUMENT](#0-purpose-scope-and-how-to-use-this-document)
  - [BLOCK A: SOFTWARE ENGINEERING FUNDAMENTALS & HYBRID SPRINT MANAGEMENT](#block-a--software-engineering-fundamentals--hybrid-sprint-management)
  - [BLOCK B: PRODUCT DISCOVERY, REQUIREMENT ENGINEERING & ADAPTIVE DOD](#block-b--product-discovery-requirement-engineering--adaptive-dod)
  - [BLOCK C: SYSTEM ARCHITECTURE, DDD & ISO/IEC 25010:2023 QUALITY MODEL](#block-c--system-architecture-ddd--isoiec-250102023-quality-model)
  - [BLOCK D: UI/UX, FRONTEND, ACCESSIBILITY (WCAG 2.2 AA) & HEADLESS VERIFICATION](#block-d--uiux-frontend-accessibility-wcag-22-aa--headless-verification)
  - [BLOCK E: BACKEND, APPLICATION ENGINEERING & RESILIENT WORKERS](#block-e--backend-application-engineering--resilient-workers)
  - [BLOCK F: API ENGINEERING, SSE STREAMING & OWASP API TOP 10 2023](#block-f--api-engineering-sse-streaming--owasp-api-top-10-2023)
  - [BLOCK G: DATABASE ENGINEERING, SQL ISOLATION, CONNECTION POOL & SOFT DELETES](#block-g--database-engineering-sql-isolation-connection-pool--soft-deletes)
  - [BLOCK H: IDENTITY, AUTHENTICATION (ARGON2ID RFC 9106), SESSIONS & MULTI-TENANCY](#block-h--identity-authentication-argon2id-rfc-9106-sessions--multi-tenancy)
  - [BLOCK I: CYBERSECURITY, OWASP TOP 10 2025, AEAD CRYPTO & WORKLOAD OIDC](#block-i--cybersecurity-owasp-top-10-2025-aead-crypto--workload-oidc)
  - [BLOCK J: NETWORKING, RESILIENCE, TIMEOUTS & ZERO TRUST](#block-j--networking-resilience-timeouts--zero-trust)
  - [BLOCK K: CLOUD ARCHITECTURE, SHARED RESPONSIBILITY & PLATFORM ENGINEERING](#block-k--cloud-architecture-shared-responsibility--platform-engineering)
  - [BLOCK L: DISTRIBUTED SYSTEMS, CONCURRENCY, SAGAS & TRANSACTIONAL OUTBOX](#block-l--distributed-systems-concurrency-sagas--transactional-outbox)
  - [BLOCK M: DEVOPS, INFRASTRUCTURE AS CODE & HARDENED CONTAINERS](#block-m--devops-infrastructure-as-code--hardened-containers)
  - [BLOCK N: CI/CD, SLSA v1.2, SBOM & THIRD-PARTY MCP/TOOL PROVENANCE](#block-n--cicd-slsa-v12-sbom--third-party-mcptool-provenance)
  - [BLOCK O: TESTING PYRAMID, QA, ISOLATED DATA & EVIDENCE-BASED GATES](#block-o--testing-pyramid-qa-isolated-data--evidence-based-gates)
  - [BLOCK P: GIT VERSION CONTROL, HYBRID GIT WORKFLOW & ATURAN KATA "PUSH"](#block-p--git-version-control-hybrid-git-workflow--aturan-kata-push)
  - [BLOCK Q: PERFORMANCE ENGINEERING, LATENCY BUDGETS & CAPACITY PLANNING](#block-q--performance-engineering-latency-budgets--capacity-planning)
  - [BLOCK R: DEPLOYMENT STRATEGIES & ZERO-DOWNTIME EXPAND/CONTRACT MIGRATION](#block-r--deployment-strategies--zero-downtime-expandcontract-migration)
  - [BLOCK S: OBSERVABILITY (OPENTELEMETRY) & GOOGLE SRE MULTI-BURN-RATE ALERTS](#block-s--observability-opentelemetry--google-sre-multi-burn-rate-alerts)
  - [BLOCK T: INCIDENT RESPONSE (SEV-1/2/3) & BLAMELESS POST-MORTEM](#block-t--incident-response-sev-123--blameless-post-mortem)
  - [BLOCK U: MAINTENANCE, DEPENDENCY LIFECYCLE & UNIFIED TECH DEBT TRACKING](#block-u--maintenance-dependency-lifecycle--unified-tech-debt-tracking)
  - [BLOCK V: DATA PROTECTION, PRIVACY (UU PDP NO. 27/2022 + PP 33/2026) & PCI DSS v4.0.1](#block-v--data-protection-privacy-uu-pdp-no-272022--pp-332026--pci-dss-v401)
  - [BLOCK W: BACKUP, 3-2-1 STRATEGY, IMMUTABLE STORAGE & RESTORE DRILLS](#block-w--backup-3-2-1-strategy-immutable-storage--restore-drills)
  - [BLOCK X: MOBILE (KEYCHAIN/KEYSTORE) & DESKTOP (ELECTRON CONTEXT ISOLATION)](#block-x--mobile-keychainkeystore--desktop-electron-context-isolation)
  - [BLOCK Y: AI / LLM ENGINEERING, INDIRECT INJECTION & AGENT GOVERNANCE](#block-y--ai--llm-engineering-indirect-injection--agent-governance)
  - [BLOCK Z: FINOPS, COST ENGINEERING & SUSTAINABILITY](#block-z--finops-cost-engineering--sustainability)
  - [BLOCK AA: INTERNATIONALIZATION (UTF-8, UTC ISO-8601) & LOCALIZATION](#block-aa--internationalization-utf-8-utc-iso-8601--localization)
  - [BLOCK AB: PRODUCT ANALYTICS & FEATURE FLAG LIFECYCLE](#block-ab--product-analytics--feature-flag-lifecycle)
  - [BLOCK AC: ENGINEERING GOVERNANCE & 4-TIER RISK MATRIX GUARDRAILS](#block-ac--engineering-governance--4-tier-risk-matrix-guardrails)
  - [BLOCK AD: DOCUMENTATION ARCHITECTURE, LIVING DOCUMENTS & FEATURE CATALOG](#block-ad--documentation-architecture-living-documents--feature-catalog)
  - [BLOCK AE: PROJECT-SPECIFIC CONFIGURATION TEMPLATE & PERMISSION MATRIX](#block-ae--project-specific-configuration-template--permission-matrix)
  - [BLOCK AF: AI AGENT OPERATING PROTOCOL & VIBECODING GOVERNANCE](#block-af--ai-agent-operating-protocol--vibecoding-governance)
  - [BLOCK AG: END-TO-END QUALITY GATES & SPRINT CHECKPOINTS](#block-ag--end-to-end-quality-gates--sprint-checkpoints)
  - [BLOCK AH: ENGINEERING DECISION FRAMEWORK (DECISION MATRICES)](#block-ah--engineering-decision-framework-decision-matrices)
  - [BLOCK AI: UNIVERSAL VS CONDITIONAL VS PROJECT-SPECIFIC RULE TIERS](#block-ai--universal-vs-conditional-vs-project-specific-rule-tiers)
  - [BLOCK AJ: FINAL NON-NEGOTIABLE ENGINEERING RULES (THE 30 COMMANDMENTS)](#block-aj--final-non-negotiable-engineering-rules-the-30-commandments)
  - [BLOCK AK: KEAMANAN AGENT CODING & OWASP AGENTIC TOP 10 2026 (BARU)](#block-ak--keamanan-agent-coding--owasp-agentic-top-10-2026-baru)
  - [BLOCK AL: CONTEXT ENGINEERING & ANGGARAN KONTEKS AGENT (BARU)](#block-al--context-engineering--anggaran-konteks-agent-baru)
  - [BLOCK AM: IMPLEMENTASI PLATFORM CLAUDE CODE (BARU)](#block-am--implementasi-platform-claude-code-baru)
  - [BLOCK AN: INTEGRITAS DATA BISNIS — UANG, WAKTU, AUDIT TRAIL (BARU)](#block-an--integritas-data-bisnis--uang-waktu-audit-trail-baru)
  - [BLOCK AO: PETA PENERAPAN PLAYBOOK KE AGENTFORGE_VER.CLAUDE (BARU)](#block-ao--peta-penerapan-playbook-ke-agentforge_verclaude-baru)
  - [BLOCK AP: SIKLUS HIDUP PROYEK, CI/CD & INFRA MINIMUM, MAINTENANCE (BARU)](#block-ap--siklus-hidup-proyek-cicd--infra-minimum-maintenance-baru)
  - [BLOCK AQ: DESAIN DATABASE UNTUK SEMUA STACK (BARU)](#block-aq--desain-database-untuk-semua-stack-baru-agentforge-130)
  - [BLOCK AR: DESAIN KODE UNTUK SEMUA STACK (BARU)](#block-ar--desain-kode-untuk-semua-stack-baru-agentforge-130)
- [PART 2 — ENGINEERING PLAYBOOK COMPREHENSIVE AUDIT REPORT](#part-2--engineering-playbook-comprehensive-audit-report)
  - [PART 2B — AUDIT VER.CLAUDE & TABEL PERBANDINGAN v3.5 vs v4.0](#part-2b--audit-verclaude--tabel-perbandingan-v35-vs-v40)
- [PART 3 — VERIFIED ENGINEERING STANDARDS & OFFICIAL REFERENCES](#part-3--verified-engineering-standards--official-references)
- [PART 4 — RECOMMENDED ENGINEERING DOCUMENTATION & REPOSITORY STRUCTURE](#part-4--recommended-engineering-documentation--repository-structure)

---

