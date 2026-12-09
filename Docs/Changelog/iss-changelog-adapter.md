# Changelog adapter: ISS Changelog

This file tells the automatic-changelog plugin how this fork documents its changes. It is
referenced by `.claude/automatic-changelog.json` (`"adapter": "custom"`).

## 1. Where entries live

The fork has its own in-game changelog window ("ISS Changelog", main menu and escape menu).
It reads every YAML file in `Resources/IssChangelog/`; each file is one tab:

| File | Tab | What goes there |
| --- | --- | --- |
| `Resources/IssChangelog/Changelog.yml` | Changelog | Everything players notice: features, fixes, balance, UI. The default. |
| `Resources/IssChangelog/Rules.yml` | Rules | Changes to the server rules. |
| `Resources/IssChangelog/Maps.yml` | Maps | New maps and changes to existing maps (also device placements on maps). |
| `Resources/IssChangelog/Admin.yml` | Admin | Admin tools, admin commands, logging. Only admins see this tab. |

One piece of work can need entries in more than one file, for example a new device
(Changelog) with a new admin command (Admin) that is also placed on the maps (Maps).

`Resources/Changelog/` is the upstream changelog. Never add fork entries there and never
change those files; upstream merges overwrite them.

A new entry goes **at the top** of the `Entries:` list, directly below the `Entries:` line.
The files are sorted newest first. Do not use the plugin's `ss14-add-entry.mjs` script:
it appends at the end and does not write the `version` field.

## 2. Format of one entry

```yaml
- author: issyman182
  version: iss14:1.14.0
  time: '2026-10-02'
  changes:
  - message: Store items can require another store item first (unlock chains); the store shows the requirement and the server enforces it.
    type: Add
  - message: 'Character editor: new Store tab.'
    type: Add
  id: 25
```

- Key order is exactly `author`, `version`, `time`, `changes`, `id`.
- `changes` items are `message` first, then `type`. The list dash is at the same
  indentation as `changes:`.
- `type` is one of `Add`, `Remove`, `Tweak`, `Fix`. Nothing else parses.
- A message is one line. Quote it with single quotes when it contains `: `, ` #`, starts
  with a quote or other special character, or ends with a colon; double a single quote
  inside (`''`). Otherwise write it plain.
- Files are UTF-8 without BOM with LF line endings. The header (`Name`, `Order`,
  `AdminOnly`) and all existing entries stay untouched.

## 3. Ids, dates, authors, versions

- `id`: highest id in **that file** plus one. Each file counts on its own.
- `time`: today's date as `'YYYY-MM-DD'`, in quotes, no time of day.
- `author`: `issyman182`, unless the user names someone else.
- `version`: `iss14:<major>.<minor>.<patch>`, the release the change ships in. Take the
  highest version in `Changelog.yml` and raise it: the minor number for new features or
  noticeable changes (`1.14.0` becomes `1.15.0`), the patch number for a pure bug fix or
  hotfix (`1.14.0` becomes `1.14.1`). Entries for the same piece of work in the other tabs
  carry the same version. If the top entry was written earlier in the same, not yet
  committed piece of work, extend that entry instead of raising the version again. When
  the user names a version, use that.

## 4. Category mapping

| Category | Type | Note |
| --- | --- | --- |
| Features | `Add` | New content, items, mechanics, UI. |
| Bug Fixes | `Fix` | |
| Improvements | `Tweak` | Changed behaviour, balance, visuals. |
| Performance | `Tweak` | Only when players can notice it. |
| Security | `Fix` | Describe the effect, not the exploit. |
| Breaking Changes | `Tweak` or `Remove` | Say what no longer works or what replaced it. |
| Refactoring | none | Not visible in the game: no entry. |

No entry either for tests, tools, build changes, documentation, and for an upstream merge
as such. An upstream merge only gets an entry for what it changes for this server's
players beyond the upstream changelog (for example a fork feature that behaves differently
afterwards, or maps that were brought back in sync).

## 5. Audience and tone

Players read this inside the game; the Admin tab is read by admins. English, plain text,
no Markdown, no file names. Say what is different in a round. Feature entries in this
fork are detailed: they name the thing first and then describe what it does in one or two
sentences. Existing entries as reference:

- `Loadout items locked behind a store purchase show an "Open store" button next to them and unlock immediately after buying, without reopening the loadout window.`
- `All station maps now have a Peer Review Console.` (Maps)
- `'New commands: banklog <player|account> [count] lists the newest bank transactions (all bookings are stored in bank_transaction); storegrant/storerevoke <player> <storeItem> manage store unlocks.'` (Admin)

## 6. Checks

After writing, run the YAML linter when a build exists
(`dotnet run --project Content.YAMLLinter`), or at least make sure the file still parses and
the ids in the file are unique and the new one is the highest.

## 7. Marking work as documented

Editing a file in `Resources/IssChangelog/` with the editing tools marks the pending
changes as documented. If nothing deserves an entry, run the plugin's
`changelog.mjs skip`.
