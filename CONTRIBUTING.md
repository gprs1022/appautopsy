# Contributing

Thanks for helping improve Android App Intelligence.

## Before opening an issue or PR

- Confirm you are working with apps/systems you own or are authorized to assess.
- Never include API keys, tokens, passwords, personal records, private APKs, or unredacted traffic captures.
- Include OS, agent, REA/MCP version, tool versions, and minimal reproduction steps.
- Distinguish observed behavior from inference and unknowns.

## Pull requests

- Keep platform-specific logic in its platform adapter/reference.
- Keep the common report schema platform-neutral.
- Do not add dependencies without explaining why and documenting installation.
- Add tests for scripts and parsers; avoid tests requiring real user devices in CI.
- Update the capability matrix whenever a claim about platform support changes.

## Scope

This project orchestrates authorized analysis; it is not a decompiler, device-management tool, mobile app store, or security certification product.

## Portable skill maintenance

- Edit `skills/` as the canonical source. Keep each skill self-contained and resolve resource paths relative to its SKILL.md.
- Keep instructions independent of model names, vendor APIs, and command aliases. Describe required capabilities and unavailable-tool fallbacks.
- Refresh the repository's `.agents/skills` copies with `python scripts/install-skills.py --target .agents/skills --force`.
- Validate installation in a temporary target; check that existing folders are protected and forced updates preserve unrelated files.
- Distribution archives are generated snapshots; rebuild them from canonical skill folders when preparing a release.
