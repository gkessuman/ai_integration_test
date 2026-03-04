# PR Governance Workflow

This workflow applies after stakeholder approval of branch outputs.

## 1) Agent Ready State
- Agent completes implementation on role branch.
- Agent posts completion summary.
- Stakeholder approves the branch output.
- Agent confirms role branch is updated with latest `main`.

## 2) Pull Request Creation
- Agent opens PR from role branch to `main`.
- PR must include:
  - scope and objective
  - changed files summary
  - validation evidence
  - risks and rollback notes
  - branch-sync evidence (`main` updates already applied)

## 3) QA Gate (Mandatory)
- QA runs required tests/checks for that role output.
- QA updates PR with pass/fail evidence.
- If QA fails:
  - QA adds findings in PR
  - PR is returned to owning agent for fixes
  - Agent pushes fixes to same branch
  - QA re-runs checks

## 4) Project Lead Review (Mandatory)
- Project Lead reviews only after QA pass.
- Decision:
  - `APPROVED` -> proceed to merge
  - `CHANGES_REQUESTED` -> notify owning agent to fix
- Agent addresses comments and updates PR.
- Repeat QA + review cycle until approved.

## 5) Merge and Continuity
- Merge only when all are true:
  - stakeholder approval exists
  - QA gate passed
  - Project Lead approved
- Merge method: standard merge commit (no force history rewrite).
- After merge:
  - Independent Assurance can run post-merge consistency check.
  - Next role starts from updated `main` to preserve consistency.

## 6) Consistency Rules
- No direct push to `main`.
- No merge without QA + Project Lead approval.
- No role may fix another role's scoped files directly without explicit reassignment.
- No PR merge if role branch is behind `main`.
