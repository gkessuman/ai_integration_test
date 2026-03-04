# Contributing Guide

## Branching
- Base branch: `main`
- Create branch per task: `role/<scope>-<task>`
- Keep branches short-lived and focused
- Sync with latest `main` before starting task work
- If `main` changes while task is in progress, update your branch before continuing

## Commit Standard
- Format: `type(scope): summary`
- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- Keep one logical change per commit

## Pre-Commit Checklist
- Confirm file changes stay within role boundaries in `AGENTS.md`
- Run relevant validation scripts/tests
- For data pipeline changes, include row-count checks and output verification
- Confirm no secrets or local machine paths are included
- Post an implementation summary for stakeholder review
- Wait for explicit verification/approval before running `git commit`

## Pull Requests
- Explain objective and scope
- Include evidence of validation
- List impacted datasets/departments
- Document risk and rollback approach
- Include verification confirmation from stakeholder
- Follow QA + Project Lead gate workflow in `docs/pr-governance-workflow.md`
- Use PR template at `.github/pull_request_template.md`
- Include branch-sync confirmation (branch contains latest `main`)

## Safety
- Do not force-push shared branches
- Prefer `git revert` for rollback
- Do not modify immutable raw data artifacts
- Do not merge PRs until QA pass and Project Lead approval are both recorded
