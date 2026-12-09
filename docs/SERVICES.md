# Userspace services

## Init system

The system uses BusyBox init. `/etc/inittab` runs early setup commands, mounts required filesystems, sets the hostname, and executes `/etc/init.d/rcS`. A getty is configured on `tty1`.

The early root OverlayFS is created by the initramfs `/init` script. The later `/etc/init.d/S40overlay` script was replaced with a no-op to avoid creating a second overlay.

## Startup sequence

The observed boot log included:

- `syslogd`
- `klogd`
- `sysctl`
- `vmtoolsd`
- network startup
- `crond`
- KERN Core
- VMware Tools

The exact ordering is controlled by init script names and the rcS implementation; confirm the current files before relying on this list as a strict dependency contract.

## KERN Core

KERN Core Python modules are installed under:

`/opt/kern/core`

The package is defined under:

`br2-external/package/kern-core/`

The package installs an init script named `S50kern-core`. The current design launches the orchestrator as a Python module:

```bash
/usr/bin/python3 -m core.kern_orchestrator
```

The application has been observed serving Flask on:

`http://127.0.0.1:8080`

The orchestrator uses SQLite at:

`/var/lib/kern/missions.db`

## Python dependencies

The current target includes Python 3.15.2 and the following observed packages:

- Flask 3.1.3
- requests 2.34.2
- Flask dependencies including blinker, click, itsdangerous, Jinja2, Werkzeug, and MarkupSafe
- requests dependencies including urllib3, certifi, charset_normalizer, and idna

These versions are snapshots from the recorded Buildroot build and should be regenerated from the actual package metadata when dependencies are updated.

## Known service improvements

- Replace Flask's development server before any production use.
- Add a proper health check and readiness signal.
- Ensure stop/restart targets only the KERN Core process, not every `python3` process.
- Define log rotation and retention.
- Ensure persistent storage is mounted before database initialization.
- Add service supervision and crash recovery.
