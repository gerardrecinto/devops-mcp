# Changelog

All notable changes are listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- Every tool now has a full description (when to use it, each argument, what it returns) and a read-only or write annotation. The text no longer says "demo mode", which a registry scan had picked up as the description.
- Fixed the site hero heading: the gradient text clashed with the word animation, so the first words were invisible and stacked.
- CI cancels an older run of the same branch when a new push arrives, so a stuck macOS runner queue does not pile up.
- README, site and package description now say the server works with any MCP client, not only Claude.

### Added
- `k8s_get_velero_backup_status`: read-only Velero report with the last successful backup and its age per schedule or namespace set, failed and partially failed backups, and a next step when Velero is missing or access is denied.
- `--transport streamable-http|sse` with `--host` and `--port`, so clients and agent frameworks that connect over the network can use the server. Defaults to stdio on 127.0.0.1.
- `--print-config <client>` prints the setup for Claude Code, Claude Desktop, Cursor, Windsurf, VS Code, Gemini CLI, Codex CLI, Zed or plain HTTP.
- `devops_mcp.evals`: scores a saved agent run (ordered must-call tools, banned tools, call budget, repeated calls) against a scenario, offline. Examples in `examples/eval_*.json`.
- `--check --live` now names the AWS error code (ExpiredToken, InvalidClientTokenId, SignatureDoesNotMatch, AccessDenied) with a fix for each, instead of just ClientError. Only the code is shown, never the message.
- `devops-mcp --check --live` makes one read-only call per configured service (GitHub, GitLab, Jenkins, ServiceNow, Slack, AWS, Kubernetes) and reports OK or FAIL with the setting to fix, so credentials and network access can be tested before anyone asks Claude a question. It exits 1 when a service fails. It never posts a message and never prints a secret. Azure, GCP and Teams are not probed.
- GitLab CI tools: `gl_get_pipeline` and `gl_list_failed_pipelines`, read-only, gitlab.com or self-hosted through `GITLAB_URL`.

## [1.4.0] - 2026-11-06

### Added
- Optional step order, so a post to Slack or Teams waits for a real read of the system it reports on.
- Tracing and SLO helpers (optional `otel` extra).
- A reusable deploy workflow with an approval gate.

### Changed
- Workflow actions are pinned to commit SHAs.
- Release assets now include the wheel, the sdist and `SHA256SUMS`.

## [1.3.1] - 2026-10-28

### Changed
- The container image is published for `linux/arm64` as well as `linux/amd64`.

## [1.3.0] - 2026-10-28

### Fixed
- Tools no longer invent data when a backend is unreachable.
- Crash-looping pods are caught by the Kubernetes tools.

### Security
- Hardened the webhook handler and the audit log.

## [1.2.1] - 2026-10-28

### Added
- A GitHub Pages site with an in-browser demo.

### Fixed
- CI lint failures and several Jenkins tool bugs (URL quoting, nested folder jobs, failing-and-rebuilding state).
- Long paths and argument names wrap on phone widths.
- The Release workflow can be run by hand with a version input.

## [1.2.0] - 2026-08-20

### Fixed
- Startup crash against `mcp` SDK 2.0.0. The server tries the 2.x import path first and falls back to 1.x.

### Added
- `docs/architecture.md` with sequence and flow diagrams.

## [1.1.0] - 2026-07-01

### Fixed
- CI was red on main: the Kubernetes and AWS modules now check for real credentials before making a live call.

### Changed
- Hardened CI, dependencies and the container image.

## [1.0.0] - 2026-06-11

### Added
- Read-only tools for Kubernetes, Jenkins, GitHub Actions, AWS, Azure, GCP, ServiceNow, Slack and Microsoft Teams.
- An audit log of every tool call.
- Per-module loading, so one failed integration does not stop the others.
- A container image at `ghcr.io/gerardrecinto/devops-mcp`.
