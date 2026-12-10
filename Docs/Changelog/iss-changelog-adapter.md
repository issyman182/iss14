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

Each file has **exactly one entry per release**. While a release is not published yet,
its entry is the top one in the file: add new changes to the end of that entry's `changes`
list and leave its `version` and `id` alone. Only when the top entry belongs to a release
that is already published does a new entry go **at the top** of the `Entries:` list,
directly below the `Entries:` line. A tab that has nothing to report for a release gets no
entry; when a tab has no entry for the unreleased version yet, create one at the top. The
entry describes the state the release ships: a fix or rework of something that is new in
the same unreleased release gets no line of its own, correct the existing line instead. The files are sorted newest first. Do not use the plugin's `ss14-add-entry.mjs` script:
it appends at the end and does not write the `version` field.

## 2. Format of one entry

```yaml
- author: issyman182
  version: iss14:1.9.0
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

- `id`: for a new entry the highest id in **that file** plus one. Each file counts on its
  own. Extending the unreleased entry does not change its id.
- `time`: today's date as `'YYYY-MM-DD'`, in quotes, no time of day. When the unreleased
  entry is extended, set it to today's date.
- `author`: `issyman182`, unless the user names someone else.
- `version`: `iss14:<major>.<minor>.<patch>`, the version of the release the entry ships
  in. The releases are the branches `release/x.y.z`. As long as a release has not been
  published, the one entry for it in every tab carries the same next version, and that
  version is **not** raised per feature or per commit. Currently the last release is `1.8.4`, so
  all new entries carry `iss14:1.9.0`. Only after a release has been published is the next
  version decided: the minor number goes up when features follow (`1.9.0` becomes
  `1.10.0`), the patch number for a pure bug fix release or hotfix (`1.9.0` becomes
  `1.9.1`). To find the current version, compare the highest version in `Changelog.yml`
  with the newest `release/x.y.z` branch: if that version is not released yet, reuse it;
  if it is, raise it as described. When the user names a version, use that.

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
