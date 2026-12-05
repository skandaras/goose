# goose distro

A fork of [aaif-goose/goose](https://github.com/aaif-goose/goose) on the `distro` branch. It adds:

- **Void**, a single dark neumorphic theme built on a 60° triangle grid, with its own line-art glyph icons. Figma is the source of truth: https://www.figma.com/design/8VwNEYbFZ4G9agouPwZZuy
- **A command blacklist hook** that blocks recursive deletes, disk wipes and similar shell commands in every project.
- **A quick launcher**: `Goose --launcher` answers inline, and `distro/bin/goose-rofi` asks goose from rofi.
- **Short approval reasons**: tool approval prompts carry a reason of 40 characters or fewer.

Rules for working on the fork are in [`DISTRO_RULES.md`](../DISTRO_RULES.md).

## Layout

| Path | What it holds |
|---|---|
| `distro/install.sh` | Installs the blacklist hook into `~/.agents/plugins/` and `goose-rofi` into `~/.local/bin/` |
| `distro/plugins/command-blacklist/` | The hook, its rules in `blacklist.txt`, and tests |
| `distro/bin/goose-rofi` | The rofi launcher script |
| `distro/design-system.json` | Figma node id and last synced commit for each component |
| `distro/scripts/check-design-sync.py` | Lists components that changed since their Figma sync, and lucide icons with no glyph |
| `distro/scripts/build-glyphs.py` | Draws the glyph set and writes `ui/desktop/src/distro/icons/glyphs.json` |
| `ui/desktop/src/theme/distro-theme.ts` | Void colour, type and shadow tokens, and `DISTRO_THEME` |
| `ui/desktop/src/styles/distro.css` | Fonts, shapes, triangle marks, lattice, accessibility fallbacks |
| `ui/desktop/src/distro/` | Glyph component and data, the triangle presence mark, and the bundled Sora and JetBrains Mono fonts (OFL) |
| `ui/desktop/distro/vite-overrides.mts` | Vite plugin that swaps lucide and the app's icon files for glyphs, and the goose loading animation for the presence mark |
| `ui/desktop/distro/harness/` | A page of restyled components, and `check.mjs` to screenshot it and run axe-core |
| `.github/workflows/distro-upstream-sync.yml` | Weekly upstream merge into a pull request |

Set `DISTRO_THEME` to `null` in `distro-theme.ts` to get upstream's theme picker back. Everything in `distro.css` is scoped to `[data-theme='void']`.

## Building and installing

The fork has no published releases: build it yourself. Install the build packages listed in `BUILDING_LINUX.md` for your distribution (plus `rpm-build` for an RPM), then:

```bash
source bin/activate-hermit
just release-binary
cd ui/desktop
pnpm install --frozen-lockfile
echo '%_build_id_links none' > ~/.rpmmacros
pnpm run make --targets=@electron-forge/maker-rpm
```

That gives `out/make/rpm/x64/Goose-<version>-1.x86_64.rpm` (use `--targets=@electron-forge/maker-deb` for a `.deb`). The Rust build takes about 20 minutes the first time.

Install it over the upstream package. On openSUSE:

```bash
sudo zypper install --allow-unsigned-rpm --oldpackage --force ./out/make/rpm/x64/Goose-*.x86_64.rpm
```

On Fedora, `sudo dnf install ./out/make/rpm/x64/Goose-*.x86_64.rpm`, or `sudo rpm -Uvh --replacepkgs --oldpackage` when the installed upstream version is the same or newer. On Debian or Ubuntu, `sudo dpkg -i out/make/deb/x64/goose_*.deb`.

The package is named `Goose` like upstream's, so it replaces an upstream `.rpm` or `.deb` in place; there is nothing to uninstall first. Settings, providers and sessions live in `~/.config/goose` and `~/.local/share/goose`, and carry over. If upstream came from Flatpak or a zip, remove that copy so only one Goose is on the menu. Then run `distro/install.sh` for the blacklist hook and `goose-rofi`.

Auto-update is off in the fork (`UPDATES_ENABLED` in `ui/desktop/src/updates.ts`): rebuild after merging an upstream release instead.

## Syncing from upstream

The `distro-upstream-sync` workflow runs every Monday, and on demand from the Actions tab. It merges the newest upstream `vX.Y.Z` tag into a `distro-sync/<tag>` branch and opens a pull request. If the merge conflicts, it opens an issue listing the files instead; on a fork with issues turned off, the run fails and its log lists the files.

Without a `DISTRO_SYNC_TOKEN` secret, the workflow uses the built-in Actions token. That token can't push a merge that changes upstream's `.github/workflows` files, and CI doesn't run on pull requests it opens. Add a fine-grained personal access token for this repository as the `DISTRO_SYNC_TOKEN` Actions secret. Give it Contents, Pull requests and Workflows write.

To merge by hand:

```bash
git fetch upstream --tags
git switch distro
git merge --no-ff v1.63.0
```

Then:

1. Resolve conflicts. They will almost always be in the files listed below.
2. Run `python3 distro/scripts/check-design-sync.py`, and update Figma for every component it lists.
3. Run the desktop checks: `pnpm run typecheck`, `pnpm run lint:check` and `pnpm test` in `ui/desktop`. For Rust changes, also run `cargo fmt` and `cargo clippy --all-targets -- -D warnings`.
4. Push. Never force-push `distro`.

Upstream's release, publish and docs workflows don't apply to this fork. Most fail without upstream's secrets anyway, and most scheduled ones check that they run on upstream. To keep the rest from running:

- Under **Settings → Actions → General → Actions permissions**, choose **Allow <owner> actions and reusable workflows**. Upstream workflows use `actions/checkout` and marketplace actions, so they fail at setup instead of running. The sync workflow uses only `git` and `gh`, so it still runs.
- To stop the failed runs from showing up at all, disable the workflows that still trigger on this fork from each one's page in the Actions tab (**⋯ → Disable workflow**): `new-model-check`, `buzz-automation`, `pr-website-preview`, `take`, and the tag- and release-triggered ones.

## Upstream files changed

Keep this table current. Each edit should stay small, so upstream merges stay easy.

| File | Change | Why |
|---|---|---|
| `AGENTS.md`, `CLAUDE.md` | Point at `DISTRO_RULES.md` | Fork rules for agents |
| `crates/goose/src/tool_call_labels.rs` | `clamp_label` and the 40-character reason | Short approval reasons |
| `crates/goose/src/acp/server.rs`, `crates/goose/src/acp/server/tool_calls/enrichment.rs` | Send the reason with the permission request | Short approval reasons |
| `ui/desktop/src/acp/adapter/permissions.ts`, `ui/desktop/src/acp/adapter/tools.ts`, `ui/desktop/src/types/message.ts` | Carry the reason to the approval card | Short approval reasons |
| `ui/desktop/src/components/ToolCallConfirmation.tsx` | Show the reason; `distro-facet` class | Approval reasons; facet shape |
| `ui/desktop/src/components/ToolCallWithResponse.tsx` | Show the reason | Short approval reasons |
| `ui/desktop/src/components/ToolApprovalButtons.tsx` | Allow once is primary, Deny is ghost | Matches the Figma approval card |
| `ui/desktop/src/components/LauncherView.tsx` | Inline answers; `distro-facet distro-launcher` classes | Quick launcher; facet shape and seed mark |
| `ui/desktop/src/main.ts` | `--launcher` flag, launcher resizing, dark window background | Quick launcher; no white flash |
| `ui/desktop/src/preload.ts` | `updateLauncher` bridge | Quick launcher grows to fit its answer |
| `ui/desktop/src/i18n/messages/*.json` | Launcher strings | New UI text |
| `ui/desktop/src/theme/theme-tokens.ts` | Register `void`; `getResolvedTheme` honours `DISTRO_THEME`; `applyThemeTokens` sets `data-theme` and the `dark` class | Forced Void theme |
| `ui/desktop/src/contexts/ThemeContext.tsx` | Resolve to `DISTRO_THEME` | Forced Void theme |
| `ui/desktop/src/utils/settings.ts` | `void` in the theme setting type | Forced Void theme |
| `ui/desktop/src/components/settings/app/AppSettingsSection.tsx` | Hide the theme card | One theme, so no picker |
| `ui/desktop/src/components/ui/button.tsx` | `data-variant`, `data-shape` | Hooks for `distro.css` |
| `ui/desktop/src/components/ui/input.tsx`, `ui/desktop/src/components/ui/switch.tsx` | `data-slot` attributes | Hooks for `distro.css` |
| `ui/desktop/src/components/Layout/NavigationPanel.tsx` | `aria-current` on the active item; `data-slot="nav-row"` | Triangle indicator and hex-pill rows, and screen readers |
| `ui/desktop/src/components/ChatInputCard.tsx` | `data-slot="chat-input-card"` | Hook for `distro.css` |
| `ui/desktop/src/components/ToolCallStatusIndicator.tsx` | `data-tool-status` | Hexagon status mark |
| `ui/desktop/src/components/ui/Diagnostics.tsx` | `distro-facet` class | Facet shape, like the other dialogs |
| `ui/desktop/src/updates.ts` | `UPDATES_ENABLED = false` | The updater installs upstream's releases, which would replace the fork |
| `ui/desktop/src/styles/main.css` | `@import './distro.css'` | Theme layer |
| `ui/desktop/vite.renderer.config.mts`, `ui/desktop/vitest.config.ts` | Add `distroOverrides()` | Glyph icon swap |
| `ui/desktop/src/App.test.tsx`, `ui/desktop/src/acp/__tests__/sessionNotificationAdapter.test.ts`, `ui/desktop/src/components/ToolCallConfirmation.test.tsx` | Cover the reason and the launcher | Tests for the changes above |
| `ui/desktop/src/contexts/ThemeContext.test.tsx` | Mock `DISTRO_THEME` to `null` | Keeps testing upstream's theme resolution |

To list them yourself: `git diff --name-status $(git merge-base distro upstream/main) distro | grep '^M'`.

## Checking the theme

```bash
cd ui/desktop
npx vitest run src/theme src/distro          # contrast, forced theme, icon swap
node distro/harness/check.mjs /tmp/void path/to/axe.min.js
```

`check.mjs` screenshots the harness in normal, `prefers-contrast: more` and `forced-colors` modes and fails on any axe-core violation. axe-core isn't an app dependency; `npm pack axe-core` gets you a copy.
