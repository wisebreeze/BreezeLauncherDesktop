# Security Policy

## Supported Versions

BreezeLauncher is under active development. Security updates are applied only to the latest released version.

| Version | Supported          |
|---------|--------------------|
| latest  | :white_check_mark: |
| < latest| :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in BreezeLauncher, please report it responsibly.

**Do NOT open a public GitHub issue for security vulnerabilities.**

Instead, please use one of the following channels:

- **GitHub Security Advisory** (preferred): go to the "Security" tab → "Report a vulnerability"
- **Email**: breeze@ifdian.net

Please include the following in your report:

- A description of the vulnerability and its potential impact
- Steps to reproduce the issue (proof of concept, if possible)
- The affected version(s) and platform (Windows / macOS / Linux)
- Any suggested mitigations or fixes

### Response Timeline

- **Acknowledgement**: within 48 hours
- **Initial assessment**: within 7 days
- **Fix or mitigation**: depends on severity, typically within 30 days for high-severity issues

We will credit reporters in the release notes once the fix is published (unless you prefer to remain anonymous).

## Scope

This policy applies to the BreezeLauncher desktop application. This repository hosts CI builds and release assets; the source code lives in a private repository and is cloned at build time.

The following are **out of scope**:

- Vulnerabilities in third-party dependencies (report to the respective upstream project)
- Issues that require social engineering or physical access to a user's device
- Vulnerabilities in the launcher's game-launching logic that only affect third-party games
- Issues in related repositories (BreezeLauncher Android, BreezeLauncherBackend) — report in their respective repos

## Special Considerations

BreezeLauncher is a desktop application that:

- Launches external processes (Java/Minecraft) — process spawning is by design, not a vulnerability
- Reads/writes files in the user's game directory — file operations are user-initiated
- Makes network requests to mod repositories (Modrinth, CurseForge) and Microsoft auth servers

Please verify that the reported issue is not expected behavior before reporting.
