# Delta Spec: host-entries

## Purpose

Guarantees that `tcharl.etchost_append` manages `/etc/hosts` entries idempotently: re-invoking the role with unchanged inputs performs no file modification when the desired entry already exists, while still removing stale entries for the same hostname when `replace: true`.

## ADDED Requirements

### Requirement: Re-invocation with an existing entry is a no-op
When the role is invoked with `ip`, `hostname`, and `replace: true` and `/etc/hosts` already contains exactly one line matching `<ip> <hostname>` (and no other line references that hostname), every task SHALL report ok or be skipped, and the run SHALL report zero changed tasks.

#### Scenario: Entry already present with replace flag
- **WHEN** the role runs with `replace: true` and `/etc/hosts` contains the exact line `<ip> <hostname>`
- **THEN** no removal task modifies `/etc/hosts`, both `lineinfile` tasks are skipped, and zero changed tasks are reported

#### Scenario: Entry absent on first run
- **WHEN** the role runs with `replace: true` and `/etc/hosts` contains no line for `<ip>` or `<hostname>`
- **THEN** a `<ip> <hostname>` entry is added (changed) and subsequent re-invocation reports zero changed tasks

### Requirement: Stale entries are removed without touching the desired entry
When `replace: true` and `/etc/hosts` contains both the exact desired line `<ip> <hostname>` and one or more other lines referencing that hostname (e.g. a previous IP), only the non-matching lines SHALL be modified; the exact desired line SHALL remain untouched by the removal tasks.

#### Scenario: Stale entry with different IP
- **WHEN** `/etc/hosts` contains `<other-ip> <hostname>` and the role runs with `replace: true` for `<ip> <hostname>`
- **THEN** the stale line is removed (changed), the desired entry ends up present, and a re-invocation reports zero changed tasks

#### Scenario: Desired line survives mid-line cleanup
- **WHEN** `/etc/hosts` contains exactly `<ip> <hostname>` and no other hostname references
- **THEN** the "Remove hostname in hostfile" task does not strip the hostname from that line

### Requirement: No-flag path is unchanged
When `replace` is undefined or false, removal tasks SHALL be skipped as today and only the `lineinfile` addition logic runs.

#### Scenario: Append without replace flag
- **WHEN** the role runs without `replace` (or with it false)
- **THEN** no line is removed from `/etc/hosts` and behavior matches the pre-change implementation
