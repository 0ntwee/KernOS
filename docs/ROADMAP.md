# Roadmap

This roadmap reflects the current prototype and is intentionally ordered around reliability before feature growth.

## Milestone 0 — Bootable prototype

**Status: achieved in VMware**

- [x] UEFI and GRUB boot.
- [x] Linux 6.6.164 starts.
- [x] Initramfs `/init` executes.
- [x] SquashFS root is discovered and mounted.
- [x] OverlayFS root is created.
- [x] `switch_root` reaches BusyBox init.
- [x] KERN Core starts.
- [x] Interactive VMware console login works.

## Milestone 1 — Reproducible baseline

- [ ] Preserve the current source and disk-image revisions.
- [ ] Record full Buildroot commit hash.
- [ ] Verify GRUB source and generated EFI image stay in sync.
- [ ] Perform repeated cold boots and reboots.
- [ ] Verify a clean build from a fresh checkout.
- [ ] Record image checksums and test results.

## Milestone 2 — Persistent state

- [ ] Design persistent data partition and filesystem.
- [ ] Mount persistent storage before KERN Core starts.
- [ ] Persist SQLite database and required configuration.
- [ ] Define missing/corrupt storage behavior.
- [ ] Implement backup and restore.

## Milestone 3 — Service reliability

- [ ] Finalize KERN Core service lifecycle.
- [ ] Add readiness and health checks.
- [ ] Add structured logs and retention.
- [ ] Add controlled crash recovery.
- [ ] Replace Flask development server for non-development deployment.

## Milestone 4 — Security and integrity

- [ ] Complete threat model.
- [ ] Add least-privilege service account.
- [ ] Define API access controls.
- [ ] Protect persistent data.
- [ ] Define signed/verified update process.
- [ ] Run security and recovery tests.

## Milestone 5 — Operational maturity

- [ ] Document upgrade and rollback.
- [ ] Add automated smoke tests.
- [ ] Define compatibility matrix.
- [ ] Establish release/versioning process.
