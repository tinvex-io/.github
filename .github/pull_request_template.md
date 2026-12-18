## 1. Change Identification & Classification (`PL-29 §4, §6.1`)

- **Change Register ID:** `CHG-2026-XXX`
- **Change Class:** <!-- Check exactly one -->
  - [ ] **Standard change** (`PL-29 §6.3` — planned change not affecting critical/important security parameters, custody, reconciliation, or smart contracts)
  - [ ] **Major change** (`PL-29 §6.4` — affects a critical/important function, security controls/firewall/IAM, rules engine, custody signing path, reconciliation engine, smart contracts, or provider interfaces)
  - [ ] **Emergency change** (`PL-29 §6.5` — P1 incident, actively exploited vulnerability, or urgent legal/regulatory mandate; **must be regularised within 5 business days**)
- **Systems / Functions Affected:** 
- **Planned Release Window (`PL-29 §6.6`):** <!-- Tue–Thu outside 12:00–14:00 Dublin reconciliation close -->

## 2. Purpose, Scope & Expected Outcome (`PL-29 §6.1`)

- **Purpose & Scope:** 
- **Roles:** Proposer: `@` · Transition/Implementation: `@` · Testing/QA: `@`

## 3. Risk Analysis & ICT Security Impact (`PL-29 §6.2`, `DORA Art. 8(3)`)

- **Failure Modes & Effect on Clients / Client Assets / Firm Records:** 
- **Impact on Existing ICT Security Measures & Additional Controls Needed (`RTS Art. 17(1)(h)`):** 
- **Containment Controls:** 

## 4. Testing & Verification Evidence (`PL-29 §6.2, §6.6`)

- [ ] Automated CI & `gitleaks` secret-scanning gates passed
- [ ] Non-production verification completed (`europe-west1` staging / Solana devnet-testnet)
- [ ] Confirmed **zero identifiable production data** used outside production (`PL-29 §6.2`, `RTS Art. 16(5)`)
- **Post-Deployment Verification Criteria:** 

## 5. Rollback Plan (`PL-29 §6.9`)

- **Rollback Procedure / Target Prior Commit SHA:** 
- [ ] Rollback restores prior build and state without loss of client records (reconciliation engine check required if ledger touched)

## 6. Governance Approvals & Concurrence (`PL-29 §5, §6.3–§6.5`)

- [ ] **Independent Technical Review:** Reviewed and `APPROVED` by a technical reviewer other than the author (`>=2` reviewers if touching smart contracts or custody path; CEO if authored by CIO)
- [ ] **CRO Second-Line Written Concurrence (`PCF-14`):** Required and attached/linked if **Major change**, **Security control change**, or **Emergency change** (`N/A` for routine Standard change)
- [ ] **Head of Safeguarding Approval (`PCF-57`):** Required if touching wallets, keys, HSMs, custody signing path, or reconciliation engine (`N/A` otherwise)
- [ ] **Emergency Regularisation Tracker (`PL-29 §6.5`):** If Emergency change, CIO/deputy pre-deployment authorisation recorded and 5-business-day retrospective approval due date set (`YYYY-MM-DD`)
