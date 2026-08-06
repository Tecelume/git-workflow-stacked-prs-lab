# Tool Comparison, Workflow Answer, and Next Test Plan — 2026-08-06

## Decision summary

Do not standardize on `gh-stack` alone for the proposed workflow yet.

The laboratory supports a narrower conclusion:

- stacked PRs are useful for one developer to publish dependent, small,
  reviewable slices;
- GitHub's current native implementation was atomic per stack in the tested
  merge race;
- it did not coordinate multiple developers globally;
- server-side merge queue and branch protection solve a different problem and
  remain necessary;
- the tested public/private feature split and private-preview status are rollout
  blockers until validated in the target organization and repositories.

The best near-term architecture is:

```text
small self-contained PR slices
+ repository-native tests and reviews
+ server-side protected merge queue
+ thin deterministic MadeiraMadeira guardrails
+ optional stack authoring client
```

A skill or script should enforce identity and workflow policy, but it must not
pretend to replace GitHub's server-side concurrency controls.

## Answer to the proposed reference flow

The stakeholder-supplied reference topology is useful as a test model:

```text
feature/subtask branches -> release/task branch -> staging/task branch
release/task branch      -> production
```

It should not be adopted as deterministic policy without validating the real
repository, Jira workflow, deployment topology, and LinearB ingestion rules.

### PR slicing

Recommended:

- one reviewable, self-contained unit per subtask PR;
- related implementation and focused tests in the same PR;
- refactoring separated when it is independently valuable and safe;
- a later integration layer may add cross-layer tests or wiring;
- every intermediate merge must leave its target branch buildable.

Not recommended:

- routinely separating a behavior change from its tests only to reduce line
  count;
- creating tiny PRs that cannot be understood or validated independently;
- using a large final promotion PR to hide the complete delivery from review;
- choosing topology only to optimize a metric rather than delivery safety.

Google's engineering guidance independently supports small, self-contained
changes with related tests in the same change, and explicitly describes stacked
changes as a way to continue development while review proceeds.

### Review versus staging

Recommended default:

1. review each self-contained slice before it becomes part of a shared delivery
   branch;
2. validate the integrated top/release state in staging;
3. route staging feedback back through new or updated reviewable slices;
4. promote only after review, integrated tests, staging evidence, and target
   branch requirements are all satisfied.

Moving all meaningful review until after staging reduces early architectural
feedback. The experiment also showed why a green isolated PR is insufficient:
another developer can change the target before merge. Staging and review are
complementary evidence, not interchangeable gates.

### LinearB caution

The public baseline model records these evidence limits:

- PRs #2, #3, and #4 were individually under 100 changed lines;
- their combined 94 changed lines were also already in the modeled elite band,
  so that baseline does not prove a size improvement;
- no human review, Jira transition, deployment event, or actual LinearB result
  was present;
- a promotion PR can be measured differently from the feature-layer PRs based
  on its base-branch and ingestion configuration.

Therefore the flow must be validated with actual LinearB data. GitHub diff size
alone cannot prove improvement to Pickup, Review, Coding, Deploy, or total Cycle
Time.

## Capability comparison

| Option | Stack authoring/review | Global concurrency | Stack-aware merge | Main adoption concern | Lab priority |
|---|---|---|---|---|---|
| GitHub `gh-stack` | yes, native CLI/UI preview | no global queue by itself | atomic per stack in this lab | private preview and observed public/private split | keep as controlled baseline |
| GitHub Merge Queue | no authoring | yes | understands queued target PRs, not hidden local stack intent | each dependent layer must become eligible for target branch; CI needs `merge_group` | required baseline |
| Mergify Stacks + Queue | yes | yes | whole-chain queue, stack-aware base/batching, cascade dequeue | GitHub App, vendor policy, `Depends-On` marker, configuration and cost | highest third-party pilot |
| Aviator Stacked PRs + MergeQueue | yes | yes | validates requested stack as one queued unit | GitHub App, account/token, modes may close lower PRs or require bypass ruleset | highest third-party pilot |
| Trunk Merge Queue | bring another authoring tool | yes | detects branch-chain dependencies and processes sequentially | each PR enqueued separately; sequential stacks trade safety for latency | pilot if queue is primary gap |
| Graphite | mature stack CLI, dashboard, IDE/review UX | Graphite queue is separate | product offers stack and queue workflows | vendor workspace/app, licensing, target branch protections and approval behavior need POC | UX-oriented pilot |
| Git Town | local branch/stack lifecycle | delegates to forge queue | no hosted stack-aware queue itself | more local convention; project recommends forge UI/queue for normal merge | low-lock-in authoring pilot |
| Sapling + ReviewStack | commit-stack authoring | no native global queue | overlapping GitHub PRs need ReviewStack for correct review UX | larger workflow/tooling shift and weaker native GitHub view | not first pilot |
| Gerrit Topics | dependency-aware review system | server-coordinated | can submit whole topics when configured | replaces the current GitHub review platform and has migration cost | exclude near term |
| Thin internal skill/scripts | policy, identity, validation, orchestration | cannot provide server atomicity | can call approved provider | must remain small and avoid reimplementing queue/SCM | build regardless of provider |

## Why Mergify and Aviator deserve the first external pilots

### Mergify

Official documentation promises:

- a CLI that creates one chained PR per logical commit;
- stack comments and revision history for review;
- whole-stack queue propagation from the top PR;
- automatic stack-aware target base;
- bottom-up batching;
- cascade dequeue when a predecessor fails;
- explicit maximum stack depth of 20.

Important contract to validate: the queue recognizes a stack only when the
physical branch chain and `Depends-On: #N` body markers both exist. That marker
must coexist safely with the single-Jira-identity rule and must not make a PR
refer to an unrelated parent task.

### Aviator

Official documentation promises:

- an open-source stacked-PR CLI;
- MergeQueue validation of a stack or sub-stack as one unit;
- sequential, parallel, and fast-forward behaviors;
- refusal when any PR in the stack has failing CI;
- optional auto-detection, with a documented warning that release-branch flows
  may be misclassified as stacks unless excluded.

Important contracts to validate: whether lower PRs are recorded as merged or
closed, how separate commits require ruleset bypass configuration, and whether
that representation preserves LinearB/Jira attribution.

## Why a thin internal guardrail layer is still needed

Market tools do not know the organization-specific delivery identity contract.
A small skill plus deterministic validators should cover only policy that the
provider cannot guarantee:

- inspect repository instructions before acting;
- require an exact Jira subtask identity for a subtask PR;
- forbid accidental parent-task references when child PRs drive delivery
  metrics;
- enforce branch, commit, PR title, and body identity consistency;
- keep related tests with behavior changes;
- verify protected-branch, required-check, review, and queue state through the
  current provider;
- warn before a stack rebase invalidates approvals;
- record the exact provider, plan, target, expected effects, and verification;
- refuse force, bypass, merge, or deployment outside approved policy.

It should not implement:

- a custom source-control server;
- a new merge queue;
- a replacement GitHub API client when `gh` or an approved connector suffices;
- guessed Jira statuses or workflows;
- synthetic LinearB results.

The provider belongs behind capability bindings. Changing Mergify, Aviator,
GitHub Queue, or another connector should change the binding and conformance
tests, not the organization delivery policy.

## Proposed acceptance test plan

### Phase 1 — target repository discovery

For two representative MadeiraMadeira repositories, record:

- GitHub plan and enabled features;
- branch/ruleset configuration;
- allowed merge methods;
- required checks and whether they handle `merge_group`;
- CODEOWNERS and approval policy;
- actual feature, release, staging, and production branches;
- deployment events and LinearB repository/branch configuration.

No mutations are needed in this phase.

### Phase 2 — two-identity native control

Use two authorized test identities and a non-production target:

- submit a two-layer stack;
- approve both layers;
- update the lower layer;
- measure stale approval invalidation on every layer;
- attempt self-approval;
- merge through the target repository's real queue;
- record PR, commit, check, merge-group, and deployment events.

### Phase 3 — multi-developer contention

Repeat this lab with at least four real developer identities:

- two compatible stacks;
- two stacks touching the same files;
- a normal independent PR entering between stack layers;
- a lower-layer change after upper-layer approval;
- queue priority and emergency-flow tests;
- failure and recovery without bypass.

Acceptance requires no partial stack merge, no protection bypass, deterministic
recovery instructions, and auditable target-branch updates.

### Phase 4 — LinearB controlled experiment

Use fictitious or approved internal Jira subtasks and compare:

- single PR delivery;
- native stack plus native queue;
- proposed feature/subtask -> release/task topology;
- one selected third-party stack-aware queue.

Collect actual LinearB inclusion, PR size, Coding Time, Pickup Time, Review Time,
Deploy Time, Cycle Time, and Jira attribution. A topology is accepted only if
its metric result matches its real delivery semantics.

### Phase 5 — external tool pilots

Run Mergify and Aviator first with the same repository, branches, commits,
identities, CI, and failure cases. Add Trunk if the main gap is queue throughput,
or Graphite if review/navigation is the main gap.

Score each candidate on:

- protection fidelity;
- multi-stack concurrency;
- review continuity after rebase;
- LinearB/Jira representation;
- CI executions and target updates;
- recovery clarity;
- permissions, data access, and vendor risk;
- licensing and operational ownership;
- uninstall/rollback behavior.

## Final recommendation for the Tech Lead discussion

Use the Celebris topology as a reference scenario, not a decided standard.
Adopt the principle of small self-contained PRs with their tests now. Do not
separate implementation and tests as a routine metric tactic. Do not postpone
all review until after staging. Require a server-side queue for shared target
branches.

Continue testing `gh-stack`, but treat it as an optional authoring client until
the target organization proves feature availability, protected multi-identity
behavior, queue compatibility, and LinearB attribution. Pilot Mergify and
Aviator against the same matrix. Build only a thin deterministic policy layer;
do not build a custom stack or merge-queue platform.

## Sources

- [This lab — native baseline](baseline-results-2026-08-05.md)
- [This lab — protected approval gate](protected-stack-results-2026-08-06.md)
- [This lab — native merge queue](native-merge-queue-results-2026-08-06.md)
- [This lab — three concurrent stacks](concurrent-gh-stack-results-2026-08-06.md)
- [GitHub Stacked PRs — working with stacks](https://github.github.com/gh-stack/guides/stacked-prs/)
- [GitHub Stacked PRs — CLI reference](https://github.github.com/gh-stack/reference/cli/)
- [GitHub — Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- [GitHub — Required reviews and stale approvals](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews)
- [Google Engineering Practices — Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html)
- [Google Engineering Practices — Navigating a CL](https://google.github.io/eng-practices/review/reviewer/navigate.html)
- [LinearB — Cycle Time guide](https://linearb.io/resources/quickstart-guide-cycle-time)
- [Mergify — Creating stacks](https://docs.mergify.com/stacks/creating/)
- [Mergify — Stacked PRs in the merge queue](https://docs.mergify.com/merge-queue/stacks/)
- [Aviator — Merging stacked PRs](https://docs.aviator.co/mergequeue/how-to-guides/merging-stacked-prs)
- [Aviator — Stacked PR troubleshooting and CI](https://docs.aviator.co/aviator-cli/faqs-and-troubleshooting)
- [Trunk — Stacked pull requests](https://docs.trunk.io/merge-queue/using-the-queue/stacked-pull-requests)
- [Graphite — Stacked PR overview](https://graphite.dev/docs/editing-branch-order-in-a-stack)
- [Git Town — Shipping stacked changes](https://www.git-town.com/commands/ship.html)
- [Sapling — GitHub PR stacks](https://sapling-scm.com/docs/git/sapling-stack/)
- [Gerrit — Submitting changes by topic](https://gerrit-review.googlesource.com/Documentation/cross-repository-changes.html)
