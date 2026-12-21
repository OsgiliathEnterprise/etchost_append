# Tasks: Fix host entry replace loop (idempotent `replace: true`)

## 1. Implement guards (design D1)

- [ ] 1.1 Prefix the "Remove ip and hostname in hostfile if flag is set" regexp with a negative lookahead excluding exactly `^<ip>\s+<hostname>$` (escaped, matching the file's existing escaping style); add a short comment explaining the guard
- [ ] 1.2 Prefix the "Remove hostname in hostfile if flag is set" regexp with the same negative lookahead so the exact desired line survives mid-line cleanup; add a short comment

## 2. Verify (design D2)

- [ ] 2.1 Run lint (`tox -e lint`) and fix any findings
- [ ] 2.2 Run molecule scenarios: converge twice in a row with `replace: true` and an already-present entry — second run SHALL report zero changed tasks from this role's tasks (add/extend a verify test asserting `/etc/hosts` contains the exact `<ip> <hostname>` line)
- [ ] 2.3 Verify stale-entry path: seed `/etc/hosts` with `<other-ip> <hostname>`, converge — stale line removed, desired entry present; re-converge reports zero changed tasks
- [ ] 2.4 Verify no-flag path unchanged (no removals when `replace` is undefined/false)

## 3. Downstream follow-up

- [ ] 3.1 Once applied and released, remove the `molecule-idempotence-notest` tag on the `tcharl.etchost_append` include in `tcharl.ansible_securehost/tasks/freeipa-client.yml` (tracked by TODO comment there)
