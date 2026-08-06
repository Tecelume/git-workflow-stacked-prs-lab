# Protected Stacked PRs — Approval Gate — 2026-08-06

## Scope

Public synthetic Tecelume experiment. Objective: test whether GitHub's native
stack workflow respects a strict `production` protection profile. This profile
is a laboratory configuration, not proof of the live MadeiraMadeira settings.

## Protection profile

Applied to `production` through GitHub's branch-protection API:

- required status check: `test`;
- branch must be up to date;
- one approving review;
- dismiss stale approvals on new commits;
- require approval of the most recent reviewable push;
- enforce rules for administrators;
- require linear history;
- require conversation resolution;
- prohibit force pushes and deletion.

GitHub exposes this configuration at the public repository's
[production branch API](https://api.github.com/repos/Tecelume/git-workflow-stacked-prs-lab/branches/production/protection).

## Stack

Native stack `#9`:

| Position | PR | Direct base | Required check | Review state |
|---|---|---|---|---|
| 1 | [#7 — LAB-201](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/7) | `production` | `test`: success | `REVIEW_REQUIRED` |
| 2 | [#8 — LAB-202](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/8) | `test/LAB-201-linearb-model` | `test`: success | `REVIEW_REQUIRED` |

The upper PR was blocked by the final-target review requirement even though its
direct base was another feature branch.

## Identity compatibility

`gh stack submit --auto --open` again generated bodies without each `LAB-*`
key. Bodies were updated explicitly before merge testing:

- PR #7 body references only `LAB-201`;
- PR #8 body references only `LAB-202`;
- branches, titles and commits use the same key as their PR body;
- co-authorship remains present.

This confirms that native auto-submit still needs an interactive description
or a deterministic post-submit body validator to satisfy the observed
MadeiraMadeira identity contract.

## Guardrail observations

### Self-approval

Command:

```bash
gh pr review 7 --approve
```

GitHub rejected the operation:

```text
GraphQL: Review Can not approve your own pull request
```

### Atomic stack merge

Command:

```bash
gh stack merge --yes --rebase
```

GitHub Stacks refused to bypass the approval gate:

```text
New changes require approval from someone other than the last pusher.
Stack merges are atomic, so nothing was merged.
```

`production` remained at
`83db3f3ad4bddf45b78fda288d858dfbd8ec1e35` after the failed attempt.

## What this proves

- required CI ran independently and passed on every layer;
- final-target review protection blocked every layer, including the PR whose
  direct base was another stack branch;
- the PR author could not satisfy their own approval gate;
- native stack merge did not bypass protection;
- failed stack merge was atomic and left `production` unchanged.

## What remains

- approval by a second authorized identity;
- stale-approval behavior after a lower-layer update;
- native merge queue and `merge_group` CI;
- production push cardinality under merge queue;
- deployment of the top stack ref to staging;
- LinearB attribution for upper PRs with feature-branch bases.

## Test applicability

This layer changes evidence only and introduces no executable behavior. No new
unit test applies to the Markdown observation. The complete existing suite of
16 tests passed before this document was committed.

## Sources

- [GitHub — About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [GitHub — About stacked PRs](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)
- [GitHub — Stacked PRs CLI commands](https://docs.github.com/en/pull-requests/reference/stacked-prs-cli-commands)
- [PR #7 check run](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060173494)
- [PR #8 check run](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060179408)
