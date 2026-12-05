# Distro rules

This repository is a fork of [aaif-goose/goose](https://github.com/aaif-goose/goose) with its own design system, a command blacklist hook and a few UI changes. These rules apply on top of `AGENTS.md` to all work on the `distro` branch.

## Design system

The Figma file is the source of truth for every visual in the desktop app:
https://www.figma.com/design/8VwNEYbFZ4G9agouPwZZuy

- Any **new** component, and any component **changed by an upstream merge or rebase**, must be added or updated in the Figma file in the same pull request.
- Record each component's Figma node id in `distro/design-system.json`, and update its `syncedAt` commit when you change it.
- Run `distro/scripts/check-design-sync.py` before opening a pull request. It lists components that changed since their last recorded Figma sync.
- Components use theme tokens only (`var(--color-*)`, `var(--shadow-*)`, `var(--radius-*)` and the Tailwind classes built from them). Never hard-code colours, shadows or radii.

## Keeping upstream merges easy

- Prefer new files under `distro/`, `ui/desktop/src/theme/distro-theme.ts` and `ui/desktop/src/styles/distro.css` over editing upstream files.
- When an upstream file must change, keep the edit small and list the file in the "Upstream files changed" table in `distro/README.md`.
- Sync from upstream by merging release tags (see `distro/README.md`). Never force-push `distro`.
