# Design: Fix host entry replace loop (idempotent `replace: true`)

## Context

`tasks/host.yml` runs five tasks when called with `ip`, `hostname`, and optionally `replace`:

1. **Remove exact line** (`replace` only): `ansible.builtin.replace` with regexp `^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\s{{ hostname }}$` → deletes any whole-line `<some-ip> <hostname>` — including the exact desired entry.
2. **Check IP presence**: read-only grep count of lines starting with `<ip>\s+`.
3. **Remove hostname mid-line** (`replace` only): regexp `^(.*)\s+{{ hostname }}(.*)$` → `\1\2`, which also matches (and strips) the exact desired line.
4./5. **lineinfile additions**: run only when the entry/IP is missing; skipped when the entry already exists.

Because tasks 1 and 3 match the exact desired line, every invocation with `replace: true` deletes it and the `lineinfile` tasks re-add it → spurious changed on every run (verified in `tcharl.ansible_securehost` molecule runs).

Verified during planning (ansible-core 2.21):
- `ansible.builtin.replace` applies anchored (`^...$`) regexps per line within multi-line files.
- Python `re` negative lookahead works through the module: pattern `^(?!<escaped-ip>\s+<escaped-hostname>$)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\s+<hostname>$` removes only non-matching lines and reports ok when nothing matches.

## Goals / Non-Goals

**Goals:**
- Zero changed tasks on re-invocation when the desired entry already exists (`replace: true`).
- Stale entries (same hostname, different IP) still removed; first-run and no-flag paths unchanged.

**Non-Goals:**
- Cleaning up blank lines left behind by `replace` with empty substitution (pre-existing cosmetic behavior).
- Rewriting the role to a single idempotent module call (e.g. one `lineinfile` per entry) — larger refactor, separate change if desired.

## Decisions

### D1: Guard both removal regexps with a negative lookahead on the exact desired line
Prefix each removal regexp with `(?!<escaped-ip>\s+<escaped-hostname>$)` so lines that already equal the desired entry are never matched:
- Task 1: `^(?!{{ ip | escaped }}\s+{{ hostname | escaped }}$)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\s+{{ hostname | escaped }}$`
- Task 3: `^(?!{{ ip | escaped }}\s+<hostname>$)(.*)\s+<hostname>(.*)$`

Escaping follows the file's existing style (`ip.replace('\.', '\\.')`, `hostname.replace("\.", "\\.")`) — keep it consistent rather than introducing a new filter.

Rationale: minimal diff (two regexp strings), no new tasks, preserves all other behavior; lookahead verified working with the module on ansible-core 2.21.
Alternative considered: add a read-only check task and gate removals on "entry not already present" — rejected: it would skip stale-entry cleanup when the desired entry coexists with a stale one (task 3's mid-line case), changing behavior beyond idempotence.

### D2: Keep `lineinfile` tasks as-is
Their existing `when:` conditions already skip both addition paths when the entry is present; no change needed once removals stop deleting it.

## Risks / Trade-offs

- [Lookahead regexps are harder to read] → add a short comment on each task explaining the guard.
- [`replace` leaves blank lines where lines were removed (pre-existing)] → out of scope; noted for a possible follow-up.
- [Consumers relying on the old "always rewrite" behavior] → none known; end state is identical, only spurious churn is removed.

## Migration Plan

None — task-file-only change, trivially reversible by revert. No version bump beyond normal release process.

## Open Questions

None blocking.
