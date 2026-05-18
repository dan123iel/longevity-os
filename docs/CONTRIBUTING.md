# Contributing to Longevity OS

Thank you for your interest in contributing! This project aims to make Medicine 3.0 accessible to everyone.

## 🌿 Branch Strategy

```
main          ← stable, production-ready
dev           ← integration branch (PRs go here)
feature/xxx   ← your feature branches
fix/xxx       ← bug fixes
docs/xxx      ← documentation only
```

## 📝 Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add ApoB trend chart
fix: correct HbA1c optimal range
docs: update biomarker reference table
refactor: simplify tracking engine logic
test: add unit tests for due date calculation
```

## 🔄 Pull Request Process

1. Branch off `dev`, not `main`
2. Write tests for new features
3. Ensure `pytest` passes locally
4. Keep PRs focused — one feature per PR
5. Reference the relevant Issue number

## 🧪 Running Tests Locally

```bash
pytest tests/ -v --cov=src
```

## 🔬 Scientific Standards

All health recommendations in this codebase must:
- Be backed by peer-reviewed evidence or established clinical guidelines
- Reference their source (book, study, guideline) in code comments
- Clearly distinguish between "optimal" and "standard normal" ranges

## ⚠️ Medical Disclaimer

Contributors must not add unverified health claims. When in doubt, mark as `evidence_level=EvidenceLevel.EXPERIMENTAL` and add a note.
