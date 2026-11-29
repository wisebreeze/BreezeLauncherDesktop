# Contributing to BreezeLauncher

Thanks for your interest in contributing!

## About This Repository

**BreezeLauncherDesktop** is the public-facing repository for BreezeLauncher's desktop edition. It hosts:

- CI/CD workflows (GitHub Actions)
- Release assets (downloadable builds)
- Issue tracking and community discussions

The application source code lives in a **private repository** ([BreezeLauncherPC](https://github.com/wisebreeze/BreezeLauncherPC)) and is cloned at build time. Pull requests with source code changes should be directed there.

## How You Can Contribute

### 🐛 Report Bugs

Use the Bug Report template when opening a new issue. Include:

- BreezeLauncher version
- Operating system (Windows / macOS / Linux)
- Steps to reproduce
- Expected vs actual behavior
- Logs (if available)

### ✨ Suggest Features

Use the Feature Request template. Describe the problem you're trying to solve and your proposed solution.

### 📝 Improve Documentation

Found a typo or unclear docs? PRs to README files are welcome directly in this repo.

### 🔒 Report Security Issues

See [SECURITY.md](../SECURITY.md) — do NOT open a public issue.

## Build System

This repository uses GitHub Actions to build BreezeLauncher on three platforms:

- **Windows** (x64) — NSIS installer + portable
- **Linux** (x64) — AppImage + deb
- **macOS** (Intel + Apple Silicon) — DMG

Builds are triggered by pushes to `main` and tags. The CI workflow:

1. Clones the private source repo (via deploy key)
2. Sets up Go + Node.js + Wails 3
3. Builds for each platform in parallel
4. Uploads artifacts to GitHub Releases

## Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>
```

**Types**: `feat`, `fix`, `refactor`, `docs`, `chore`, `ci`, `build`

## Pull Request Process

1. Fork the repository
2. Create a branch: `docs/<short-desc>`, `ci/<short-desc>`, `chore/<short-desc>`
3. Write clear commit messages
4. Open a Pull Request and fill in the template
5. Respond to review feedback

### PR Checklist

- [ ] Commit messages follow Conventional Commits
- [ ] No source code changes (this repo is CI/release only — source PRs go to BreezeLauncherPC)
- [ ] CI workflow changes tested (if applicable)

## Questions?

Open an issue with the `question` label, or start a Discussion.
