# Native Merge Queue and Public-Stack Recovery — 2026-08-06

## Scope

Public synthetic Tecelume experiment. The objective was to test GitHub's native
merge queue against a dependent PR chain and against independent and conflicting
work from multiple isolated developer workspaces.

This repository contains fictitious `LAB-*` identities only. The configuration
below is a laboratory profile, not proof of a live MadeiraMadeira repository
configuration.

## Queue configuration

Repository ruleset
[`20483444`](https://github.com/Tecelume/git-workflow-stacked-prs-lab/rules/20483444)
was applied to `production` with:

- merge method `REBASE`;
- grouping strategy `ALLGREEN`;
- one to three PRs per merge group;
- up to five groups building concurrently;
- no bypass actors;
- required `test` status check from branch protection;
- enforced linear history, conversation resolution, administrator protection,
  and prohibition of force push and branch deletion.

The one-review gate used by the prior experiment was temporarily disabled
because the laboratory had only one authenticated GitHub identity. All other
protections remained active.

### Auto-merge prerequisite

The first attempt to enqueue [PR #7](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/7)
failed even though its PR check was green:

```text
GraphQL: Auto merge is not allowed for this repository
```

After repository auto-merge was enabled, the same `gh pr merge 7 --rebase`
command entered the PR into the queue at position 1. This is a required
repository prerequisite for CLI queue submission, not a protection bypass.

## Single-PR queue observation

| Evidence | Result |
|---|---|
| PR | [#7 — LAB-201](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/7) |
| Queue CI | [`merge_group` run 31060535103](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060535103), success |
| Production commit | `a180693a73953ead94421051d46cf4bf6fd9708d` |
| Production observer | [run 31060563026](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060563026), success |
| Production updates | one |

GitHub created a temporary
`gh-readonly-queue/production/pr-7-*` branch, ran the required check against
the merge group, and updated `production` only after the check passed.

## Public Stacked PR capability failure

The dependent PR chain had been submitted as native stack `#9`. While the
repository was public, the following contradictory state became observable:

- local `.git/gh-stack` still described the stack;
- `gh stack view` still rendered PRs #7, #8, and #10 as a stack;
- each pull-request REST response returned `"stack": null`;
- `GET /repos/Tecelume/git-workflow-stacked-prs-lab/stacks` returned `404`;
- `gh stack merge --yes --rebase` returned
  `Stacked PRs are not enabled for this repository`;
- `gh stack unstack 9` returned `stack #9 not found on GitHub`.

The official `gh-stack` project and REST reference identify Stacked PRs as a
private preview whose endpoints only work for repositories where the feature
is enabled. A second private synthetic repository in the same organization
returned `200 []` from the stacks endpoint, while this public repository
returned `404`.

### Failed automatic recovery

After #7 merged, `gh stack sync` did all of the following locally:

- fast-forwarded local `production`;
- skipped the merged #7 layer;
- rebased #8 onto the new `production`;
- rebased #10 onto #8;
- atomically pushed the two rewritten branches.

It could not update the remote stack. PR #8 remained based on the old
`test/LAB-201-linearb-model` branch, became `DIRTY`, and temporarily displayed
432 additions across six files instead of the intended LAB-202 layer.

Both supported base-update interfaces rejected correction:

```text
GraphQL: Cannot change the base branch because the pull request is part of a stack.
```

```text
HTTP 422: Cannot change the base branch because the pull request is part of a stack.
```

The recovery required closing #8 without merge and recreating its rebased head
as [PR #14](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/14)
against `production`. The replacement contained one commit, three files, and
201 additions: the intended LAB-202 scope. This recovery loses the original
PR's review/check continuity and therefore is operationally material.

## Independent concurrent work

PR #14 was queued immediately before independent
[PR #11 — LAB-302](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/11).

| PR | Merge-group run | Merged at | Resulting commit |
|---|---|---|---|
| #14 | [31060811732](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060811732) | `2026-08-06T00:48:02Z` | `945890e7b433aaf5f3055ac8460182de1a6ee71e` |
| #11 | [31060812894](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060812894) | `2026-08-06T00:48:02Z` | `c747238342c228e3ad33eaf18348dbbce0a8258a` |

Both merge-group checks passed. GitHub merged the two PRs at the same recorded
instant and emitted one production update, observed by
[run 31060839655](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060839655).

This proves that the native queue can batch compatible work from independent
developers and validate the accumulated state before a single target-branch
update.

## Conflicting concurrent work

Two additional isolated workspaces created green PRs from the same production
SHA:

- [PR #12 — LAB-301](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/12)
  created `scripts/concurrent_counter.py` with variant A;
- [PR #13 — LAB-303](https://github.com/Tecelume/git-workflow-stacked-prs-lab/pull/13)
  created the same paths with incompatible variant C behavior.

Each PR passed its isolated `pull_request` CI. Both were then submitted to the
queue.

| Observation | Evidence |
|---|---|
| A passed combined queue CI | [merge-group run 31060854443](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060854443) |
| A merged | PR #12, commit `b43e9a02b13b73a56055999bd6a2660af267b090` |
| Target update | [production observer 31060882105](https://github.com/Tecelume/git-workflow-stacked-prs-lab/actions/runs/31060882105) |
| C after A | PR #13 became `DIRTY` and left the queue without merging |
| Merge-group CI for C | none was created after the incompatibility became known |

The timeline records both #12 and #13 entering the queue and the
`github-merge-queue[bot]` removing them at `2026-08-06T00:48:51Z`; #12 then
merged, while #13 remained open and conflicted.

## What this proves

- native queue validates accumulated target-branch state through
  `merge_group` CI;
- compatible PRs can share one production update;
- a green isolated PR is not assumed to remain mergeable after another
  developer lands conflicting work;
- incompatible work is removed without a partial merge;
- queue state requires the queue-specific GraphQL fields; ordinary PR JSON did
  not expose membership during this experiment;
- native queue coordinates repositories globally, while `gh-stack` metadata
  coordinates only an individual dependent chain.

## What this does not prove

- review behavior with two distinct authorized identities;
- production deployment or staging promotion;
- a real LinearB ingestion result;
- availability or pricing for a private MadeiraMadeira repository;
- that every CI provider responds correctly to `merge_group` events.

## Sources

- [GitHub — Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- [GitHub — Merging a pull request with a merge queue](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue)
- [GitHub Stacked PRs — REST API](https://github.github.com/gh-stack/reference/rest-api/)
- [GitHub Stacked PRs — CLI reference](https://github.github.com/gh-stack/reference/cli/)
- [GitHub — Approving a pull request with required reviews](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews)
- Public PRs and GitHub Actions runs linked in the evidence tables above
