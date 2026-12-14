# Release checklist
- [ ] Confirm Docker login, smoke checks, backup/restore and final 77-test OK.
- [ ] Review source, dependencies, vendor licenses and sanitized screenshots.
- [ ] Choose license and repository visibility.
- [ ] Run `python scripts/review_git.py` after staging; inspect staged diff locally.
- [ ] Confirm CI is green before tagging.

Initialize Git only if not already initialized: `git init -b main`. Review `git status --short`, then `git add .`, `python scripts/review_git.py`, `git diff --cached --stat`. Inspect staged content locally for secrets; never paste credentials. Commit with `git commit -m "Prepare AdminPro v1.0.0"`. Create an empty repository on GitHub (private initially recommended), add its actual URL with `git remote add origin <repository-url>` only if no origin exists, and push `git push -u origin main`. After CI passes and release review, `git tag -a v1.0.0 -m "AdminPro v1.0.0"` then `git push origin v1.0.0`. Create the GitHub release from that tag. No publishing or tagging is automatic.
