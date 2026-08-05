# Native Stacked PRs Baseline — 2026-08-05

## Scope

Synthetic, private Tecelume experiment. No MadeiraMadeira code, credentials, or
business data. Objective: test native GitHub Stacked PR mechanics before using
them as evidence in a workflow decision.

## Environment

- repository: `Tecelume/git-workflow-stacked-prs-lab`;
- trunk: `production`;
- GitHub CLI: `2.96.0`;
- official extension: `github/gh-stack v0.1.0`;
- merge method: `rebase`;
- stack: `#5`;
- branch protection: unavailable in this private repository under the current
  Tecelume plan; GitHub returned `HTTP 403` requesting GitHub Pro or public
  visibility;
- merge queue: not configured and not tested.

## Stack

| Position | Key | PR | Direct base | Focused files | CI |
|---|---|---|---|---|---|
| 1 | `LAB-101` | [#2](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/2) | `production` | domain + domain tests | passed |
| 2 | `LAB-102` | [#3](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/3) | `feat/LAB-101-domain` | API + API tests | passed |
| 3 | `LAB-103` | [#4](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/4) | `feat/LAB-102-api` | UI + UI tests | passed |

Each layer was developed with a failing test first. The complete stack passed
ten tests before submission. GitHub ran the `ci/test` job independently for all
three PRs, including the PRs whose direct base was another feature branch.

## Merge evidence

Command:

```bash
gh stack merge --yes --rebase
```

Observed result:

- PRs `#2`, `#3`, and `#4` were merged in one stack operation;
- `production` moved from `9174116b34655b429bfccfdb748bd0f4b68b6376`
  to `75bbef4f5df9f7a617d79dffc5917013593862ff`;
- GitHub emitted one `push` workflow run:
  [production-observer #31024038752](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31024038752);
- the push payload contained `commit_count: 3`, `forced: false`, and the exact
  `before`/`after` SHAs above;
- `production` retained three linear commits, one per PR, each with one parent;
- every commit retained `Co-authored-by: Claude <noreply@anthropic.com>`;
- `gh stack sync --prune` fast-forwarded the trunk and removed the three merged
  local branches cleanly.

This proves one production update only for this exact baseline: private repo,
no branch protection, no merge queue, `gh-stack v0.1.0`, and rebase merge.

## MadeiraMadeira compatibility finding

`gh stack submit --auto --open` generated titles containing each `LAB-*` key,
but generated PR bodies without that key. The current MadeiraMadeira integrity
Action requires branch, PR title, PR body, and every commit to contain the same
single Jira key. Therefore the automatic submit mode, without body editing,
would fail the current integrity contract.

Possible compatible path: interactive `gh stack submit` with explicit body per
layer, followed by deterministic validation. This remains untested against the
actual Action in a MadeiraMadeira repository.

## What this baseline does not prove

- behavior with MadeiraMadeira branch protection or rulesets;
- behavior with required approvals;
- grouping and deployment count under merge queue;
- LinearB attribution when upper PRs target feature branches directly;
- deployment of the top-of-stack artifact to staging without merging;
- rollback, migrations, partial stack merge, or multi-developer handoff;
- compatibility with every MadeiraMadeira repository workflow.

## Sources

- [GitHub — About stacked PRs](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)
- [GitHub — Stacked PRs CLI commands](https://docs.github.com/en/pull-requests/reference/stacked-prs-cli-commands)
- [GitHub — Pull request merge methods](https://docs.github.com/en/pull-requests/reference/pull-request-merges)
- [MadeiraMadeira — immutable LinearB integrity Action](https://github.com/madeiramadeirabr/service-employee-access-manager/blob/22765ea9f01902c7aaea75bb05a0107ac5863382/.github/actions/linearb-integrity/linearb_integrity.py)
- [MadeiraMadeira — backend CI coordinator](https://github.com/madeiramadeirabr/service-employee-access-manager/blob/production/.github/workflows/coordinate.yml)

