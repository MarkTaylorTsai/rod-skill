# Security policy

## Supported versions

Only the latest release on `main` gets fixes.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's
[private vulnerability reporting](https://github.com/MarkTaylorTsai/rod-skill/security/advisories/new)
for this repository, and include the steps to reproduce and the version you used.
You should get a reply within a week.

## Scope

The skills contain no secrets and the CLI makes no network calls. The most likely issues are path
handling in manifests (for example a manifest that reads files outside its package) and environment
substitution leaking values into rendered output.
