# Contributing to KernOS

KernOS is currently a privately maintained experimental project. This document records the preferred development workflow.

## Working principles

1. Preserve a known-good bootable image before changing boot-critical components.
2. Prefer one coherent change set over repeated speculative edits.
3. Diagnose first; record command output and the exact failure.
4. Keep generated Buildroot output and disk images out of Git.
5. Update the relevant documentation in the same change as behavior or configuration changes.
6. Mark uncertain or unverified behavior explicitly.

## Change checklist

- [ ] Explain the problem or objective.
- [ ] Identify affected components and configuration symbols.
- [ ] Record the current known-good revision or image.
- [ ] Make the smallest coherent change.
- [ ] Build and test using the documented procedure.
- [ ] Record the result in `docs/STATUS.md` and/or `docs/CHANGELOG.md`.
- [ ] Check that no secrets, keys, credentials, or generated images are included.

## Commit style

Prefer concise imperative subjects, for example:

- `docs: document initial boot architecture`
- `kernel: enable VMware display support`
- `init: improve KERN Core service supervision`

The project is private at this stage; external contribution policy can be added if the repository becomes public.
