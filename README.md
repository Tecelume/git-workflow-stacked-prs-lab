# GitHub Stacked PRs Workflow Lab

Public Tecelume laboratory for validating whether GitHub Stacked PRs can
support a workflow with small Jira-linked PRs and coordinated delivery.

This repository contains synthetic code and fictitious `LAB-*` keys only. It
does not define MadeiraMadeira policy.

## Questions

1. Can every dependent layer remain a separately reviewable PR with one key?
2. Do required checks and branch rules apply to every layer against the final
   target branch?
3. Does merging a complete stack produce one or multiple updates to
   `production` under each merge and queue configuration?
4. Can each layer include its own focused tests while the top layer adds an
   integration test?
5. What history rewriting and `--force-with-lease` operations occur during
   update, rebase, handoff, and conflict resolution?
6. Can another developer restore the complete remote stack after handoff?

## Planned matrix

| Scenario | Protection | Merge queue | Expected evidence |
|---|---|---|---|
| A | none | no | Baseline stack, PRs, commits, push/deploy runs |
| B | reviews + required CI | no | Every layer blocked until requirements pass |
| C | reviews + required CI | yes | Merge groups and number of production updates |
| D | required CI | no | Handoff after submit and checkout from clean clone |
| E | required CI | no | Mid-stack change, cascading rebase, updated SHAs |

No result is generalized until the repository configuration matches the
target repository and the evidence is recorded.

## Results

- [Native Stacked PRs baseline — 2026-08-05](docs/baseline-results-2026-08-05.md)
- [Protected Stacked PRs — approval gate — 2026-08-06](docs/protected-stack-results-2026-08-06.md)
- [Native merge queue and public-stack recovery — 2026-08-06](docs/native-merge-queue-results-2026-08-06.md)
- [Three concurrent gh-stack developers — 2026-08-06](docs/concurrent-gh-stack-results-2026-08-06.md)
- [Tool comparison, workflow answer, and next test plan — 2026-08-06](docs/tool-comparison-and-recommendation-2026-08-06.md)
- [Shareable HTML evidence report — 2026-08-06](docs/git-workflow-evidence-2026-08-06.html)

## Local checks

```bash
rtk python3 -m unittest discover -s tests -v
rtk git diff --check
```
