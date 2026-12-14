# Changelog

## 0.4.0

### Added

- `security_ssh_port`: SSH port shared by `sshd_config` and the UFW limit rule.
- `reboot_if_needed_enabled`: apply updates without rebooting; the host can be
  restarted later manually.

### Changed (breaking)

- `bootstrap_user_name` is now required in inventory (previously the
  security role defaulted it to `ansible`).
- `security_ssh_extra_allowed_users` no longer defaults to `[ansible]`.
- Keys for accounts in `users_accounts` are now managed exclusively;
  keys added by hand are removed on the next run.
- Accounts with `sudo: false` are removed from the `sudo` group.

### Fixed

- Rotated password hashes in the vault are now applied to existing
  accounts.
- chrony and fail2ban service state is enforced on repeat runs.
- SSH rollback only restarts sshd when a restore changed something.
- AllowUsers no longer locks out a renamed provisioning account.
- The Docker apt repository works on ARM hosts (dropped hardcoded amd64).
- `swapoff` only runs when the swap file itself is active.
- The cleanup cron reports errors to cron mail instead of discarding stderr.
- Build cache size unified between the daemon gc policy and the weekly cron
  (5GB default).
- Swap spec declares sizes as integers.
- Kernel sysctl runs no longer fail on stale Docker interface entries
  left in the persistent sysctl file.
- Disabling automatic reboots now removes a previous "true" setting
  instead of leaving it in place.
- Molecule: idempotence no longer fails on apt cache refresh; the rollback
  scenario defines required vars; sshd tests assert effective configuration.

## 0.3.0

- Cap journald disk usage with `SystemMaxUse=1G`.
- Seed `/etc/docker/daemon.json` with log rotation (`max-size`, `max-file`)
  and builder garbage collection on first run.
- Replace the aggressive weekly prune with a selective cleanup: images older
  than 168h, plus `docker builder prune --keep-storage=5GB`.
- Document the new docker and security role variables in `argument_specs`.

## 0.2.2

- Install sudo before configuring bootstrap sudoers.
- Fix Galaxy setup instructions and documentation links.

## 0.2.1

- Fix the users role failing when an account has `sudo: false`.

## 0.2.0

- Debian 13 support: the Docker role now resolves the apt repository and GPG
  key from the target distribution, and asserts the host is Ubuntu or Debian.
- Fix the swap role on hosts where hardware facts are missing.
- Fix fail2ban config validation in check mode.
- Docs: `--check --diff` preview command, and a note that removing an account
  from `users_accounts` blocks new SSH logins.

## 0.1.2

- Quick start is now pure Galaxy.
- Inventory is documented as user-owned.
- Absolute links in role READMEs so they resolve on Galaxy. 

## 0.1.1

- Add per-role READMEs and role metadata required by Galaxy import.

## 0.1.0

- Provision a hardened Docker host from a fresh Ubuntu server.
- Initial packaging as the `jezmn.ansible_hardened_docker_host` collection.
