# Three Concurrent gh-stack Developers — 2026-08-06

## Scope

Synthetic experiment with three isolated developer clones and three real
GitHub Stacked PR stacks targeting the same `production` branch. No
MadeiraMadeira code, identifiers, credentials, or repository data were used.

The private laboratory was
`Tecelume/git-workflow-gh-stack-multidev-private-lab`. Its synthetic results
are reproduced here so the evidence remains shareable from the public lab.

## Why a second repository was necessary

The public laboratory returned `404` for GitHub's private-preview stacks API.
A newly created private repository in the same organization returned `200 []`,
and `gh stack submit` successfully created remote stacks.

The private repository could not reproduce a production-grade protected
environment under the organization's current plan:

```text
HTTP 403: Upgrade to GitHub Pro or make this repository public to enable this feature.
```

That error occurred for both classic branch protection and repository
rulesets. Repository auto-merge also remained disabled. Therefore this test
isolates concurrent native-stack behavior; it does not claim that unprotected
private merging is an acceptable delivery configuration.

This creates a material pilot constraint in the tested organization:

```text
private repository -> native Stacked PRs preview available
public repository  -> queue/protection available, stacks endpoint unavailable
```

An enterprise target organization may expose a different feature matrix and
must be tested directly.

## Three submitted stacks

All six PRs were ready, independently green, and created from common trunk
`b43e9a02b13b73a56055999bd6a2660af267b090`.

| Developer | Stack | Bottom PR | Top PR | Relationship |
|---|---:|---|---|---|
| B | #3 / ID `184129` | #1, LAB-421, `1389e6c` | #2, LAB-422, `c6bc8a0` | independent formatter change |
| A | #6 / ID `184132` | #4, LAB-411, `246bd18` | #5, LAB-412, `4117339` | counter implementation A |
| C | #9 / ID `184142` | #7, LAB-431, `a5dfeeb` | #8, LAB-432, `e826947` | incompatible alternative to A |

Every layer was developed with a failing test first and a green complete suite.
The upper PR in each stack used the lower branch as its direct base and showed
only its layer diff.

## Concurrent merge trigger

Three subagents executed exactly one command from their independent clones:

```bash
gh stack merge --yes --rebase
```

No agent retried, synchronized, resolved a conflict, changed configuration, or
manually merged a PR after the trigger.

### Results

| Stack | Start evidence | Exit | Exact outcome |
|---|---|---:|---|
| #3 / B | production `b43e9a0`; pre-record `00:57:12Z` | 0 | merged #1 and #2, final `3d1ee5d` |
| #6 / A | production `b43e9a0`; command start `00:57:21Z` | 0 | merged #4 and #5, final `3b079bd` |
| #9 / C | production `b43e9a0`; command start `00:57:21.300095Z` | 4 | `Base branch was modified`; atomic refusal |

Stack B merged first:

```text
Merging #1, #2 into production via rebase...
✓ Merged #1, #2 into production (3d1ee5d)
```

Stack A then merged on the updated target:

```text
Merging #4, #5 into production via rebase...
✓ Merged #4, #5 into production (3b079bd)
```

Stack C conflicted with A and failed:

```text
Merging #7, #8 into production via rebase...
✗ merge failed: Base branch was modified. Review and try the merge again.
Stack merges are atomic, so nothing was merged.
```

## Target-branch evidence

Final first-parent sequence observed on `production`:

```text
3b079bd LAB-412 — stack A top
01ff9e0 LAB-411 — stack A bottom
3d1ee5d LAB-422 — stack B top
b8868e5 LAB-421 — stack B bottom
b43e9a0 common starting point
```

Two distinct production pushes were emitted:

- `3d1ee5d` for stack B, observer run `31061310267`;
- `3b079bd` for stack A, observer run `31061315527`.

The four compatible PRs remained distinct commits, but the two stacks were not
a single globally atomic delivery. Stack C remained open in full: neither its
bottom nor top PR was partially merged.

## Interpretation

### What gh-stack handled well

- each developer owned an isolated local stack;
- each layer remained independently reviewable and testable;
- one command submitted two linked PRs;
- one command atomically merged a complete compatible stack;
- the conflicting stack did not partially land;
- independent stack B remained intact when stack A landed afterward.

### What gh-stack did not coordinate

- no global ordering contract existed among the three developers;
- two compatible stacks produced two production updates;
- the losing conflicting developer received a retry/review requirement;
- no combined CI validated stacks A and B together before both updates;
- the tool did not replace server-side review, protection, or merge queue;
- the authoring tool alone could not prevent concurrency-related rework.

The observed success order also did not follow the agents' pre-record timestamps
in a way a developer could safely predict. A centralized queue, not client-side
timing, is the correct place to decide global integration order.

## Caveats

- the three workspaces shared one GitHub account, so this test models
  concurrent clones and processes, not distinct review identities;
- two-identity self-approval and stale-approval behavior remain a separate
  acceptance test;
- the private repository lacked target-branch protection under the tested plan;
- the code paths and LAB identities were intentionally synthetic;
- timing is observational and should not be treated as a performance benchmark.

## Sources

- [GitHub Stacked PRs — working with stacks](https://github.github.com/gh-stack/guides/stacked-prs/)
- [GitHub Stacked PRs — CLI reference](https://github.github.com/gh-stack/reference/cli/)
- [GitHub Stacked PRs — REST API and private-preview scope](https://github.github.com/gh-stack/reference/rest-api/)
- [GitHub — protected branch availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- Private synthetic PRs #1, #2, #4, #5, #7, and #8 and observer runs recorded above
