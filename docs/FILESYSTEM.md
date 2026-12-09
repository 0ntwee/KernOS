# Filesystem and persistence

## Current layout

The prototype uses:

- SquashFS for the immutable base root.
- OverlayFS for a writable merged root.
- tmpfs for OverlayFS upper and work directories.
- A separate `/run` tmpfs for runtime state.

In the current VMware test, the SquashFS partition was discovered as `/dev/sda2`. Treat this device name as an observation from one VM layout, not a universal identifier. The boot script should ultimately identify the partition robustly, preferably by filesystem label or UUID.

## What survives reboot?

The lower SquashFS image is part of the disk image and remains unchanged during normal operation. Writes made to the tmpfs-backed OverlayFS upper layer are volatile and disappear after reboot.

The SQLite database path used by KERN Core is:

`/var/lib/kern/missions.db`

Because `/var/lib/kern` currently resides in the volatile overlay, the database must be considered non-persistent until a persistent data filesystem is mounted there.

## Planned persistence design

The intended next step is to separate persistent application state from the ephemeral root overlay. Candidate mount points include:

- `/var/lib/kern` — database and durable application state.
- `/etc/kern` — managed system/application configuration, if required.
- `/var/log/kern` — logs, depending on retention policy.

The exact partition/filesystem design is not finalized. Do not implement mount assumptions until partitioning, failure behavior, permissions, backup, and recovery have been designed.

## Requirements for a persistent design

- Mount persistent storage before starting KERN Core.
- Define behavior when the data partition is missing or corrupt.
- Set ownership and permissions explicitly.
- Use filesystem checks and safe shutdown behavior where appropriate.
- Keep secrets out of the base image and Git.
- Document backup and restore procedures.
