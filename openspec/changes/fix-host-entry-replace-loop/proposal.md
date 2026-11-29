# Proposal: Fix host entry replace loop (idempotent `replace: true`)

## Why

When `tcharl.etchost_append` is called with `replace: true` and `/etc/hosts` already contains the exact desired `<ip> <hostname>` line, its removal tasks still delete that line on every run (`tasks/host.yml`: "Remove ip and hostname in hostfile if flag is set..." matches the exact entry; "Remove hostname in hostfile if flag is set" also matches it), which the `lineinfile` tasks then re-add. Every invocation therefore reports spurious changed tasks, masking real drift and blocking idempotence checks upstream (e.g. `tcharl.ansible_securehost`'s molecule `idempotence` action currently excludes this role via `molecule-idempotence-notest`).

## What Changes

- Guard both removal tasks so they only remove lines that do **not** already match the desired `<ip> <hostname>` entry:
  - "Remove ip and hostname in hostfile if flag is set..." keeps its whole-line IP pattern but adds a negative lookahead excluding exactly `^<ip>\s+<hostname>$`.
  - "Remove hostname in hostfile if flag is set" (mid-line cleanup) gets the same guard so it cannot strip the hostname from the exact desired line.
- Net behavior: when the entry already exists, both removal tasks report ok and the `lineinfile` tasks are skipped → zero changed on re-invocation. When a stale entry with a different IP exists, only that stale line is removed (changed) and the entry is (re)added — same end state as today.
- No change to first-run behavior or to the no-flag (`replace` undefined/false) path.

## Capabilities

### New Capabilities

- `host-entries`: appending/replacing `/etc/hosts` entries is idempotent — re-invoking with the same `ip`, `hostname`, and `replace: true` performs no file modification when the desired entry already exists, while still removing stale entries for the same hostname.

### Modified Capabilities

(none — this repo has no existing specs)

## Impact

- **Code**: `tasks/host.yml` only (two regexp guards).
- **Behavior**: re-invocations with an up-to-date entry become no-ops; stale-entry cleanup and first-run behavior are unchanged.
- **Consumers**: `tcharl.ansible_securehost` can drop its `molecule-idempotence-notest` exclusion for this role once this change is applied (tracked by a TODO comment there).
