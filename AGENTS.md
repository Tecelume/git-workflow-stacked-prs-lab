# AGENTS.md

Public synthetic laboratory for validating GitHub Stacked PR semantics. No MadeiraMadeira
source code, credentials, production data, or proprietary business content.

- Use `rtk` for shell commands. Use `rtk proxy` only when the wrapper cannot
  forward an official `gh stack` command.
- Use fictitious Jira-style keys matching `LAB-[0-9]+`.
- Every PR layer must contain one executable identity and its corresponding
  tests or an explicit non-applicability reason.
- Never bypass checks or repository protection.
- `--force-with-lease` is allowed only when issued by the official `gh stack`
  workflow against branches created for this laboratory.
- Record repository configuration, command version, workflow run, PR, commit,
  and observed result before drawing conclusions.
