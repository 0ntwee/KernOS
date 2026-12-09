# Security policy

KernOS is an experimental operating-system project and is not currently suitable for production or safety-critical deployment.

## Scope

Security work should focus on defensive system hardening, integrity, availability, least privilege, secure configuration, and safe service operation. Military applications are outside the intended scope of this project.

## Reporting

Because the repository is private and no public disclosure process has been established, security findings should be recorded privately by the project owner. Do not publish credentials, private keys, access tokens, or sensitive host/network information in issues or commits.

## Current limitations

- The writable OverlayFS upper layer currently resides in tmpfs and is volatile.
- KERN Core's Flask development server has been used for the current prototype; it must not be treated as a production deployment server.
- The API currently binds to loopback (`127.0.0.1`).
- Authentication, authorization, service sandboxing, update integrity, and a complete threat model remain to be designed and tested.
