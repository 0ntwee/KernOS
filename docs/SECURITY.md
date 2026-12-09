# Security design notes

This is a working design note, not a completed security audit.

## Principles

- Least privilege for services and users.
- Immutable base system where practical.
- Explicit trust boundaries between kernel, init, persistent data, and applications.
- No secrets in source control or the base image.
- Defensive, authorized use only; military applications are outside the project's intended scope.

## Current exposure and limitations

- Flask currently binds to loopback (`127.0.0.1:8080`), limiting network exposure in the current prototype.
- Flask's built-in development server is not suitable for production.
- The service's authentication and authorization model is not yet documented or verified.
- Persistent state and backup protections are not yet implemented.
- VMware Tools and host/guest integration require a separate security review.
- A full threat model, secure update process, and integrity verification are future work.

## Security checklist

- [ ] Define threat model and trust boundaries.
- [ ] Create dedicated unprivileged service account.
- [ ] Restrict file permissions for databases, logs, and configuration.
- [ ] Define API authentication and authorization.
- [ ] Review network listeners and firewall policy.
- [ ] Protect update artifacts and verify integrity.
- [ ] Define secure backup and restore.
- [ ] Review kernel and package attack surface.
- [ ] Test recovery from corrupted or missing persistent data.
