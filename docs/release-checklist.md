# Release candidate checklist

- [x] Record dev3 local and remote QA baseline.
- [ ] RC1 Linux compatibility and browser jobs pass.
- [ ] Review line and branch coverage; investigate gaps (90% is a proposed target, not an enforced threshold).
- [ ] Build wheel and sdist; Twine strict check passes.
- [ ] Install both artifacts in isolated environments and pass smoke tests.
- [ ] Verify package name availability before publishing.
- [ ] Review dependency bounds and pytest warning.
- [ ] Owner approves licence and package metadata.
- [ ] Review security limitations and manual visual acceptance.
- [ ] Owner approves merge, tag and public distribution separately.

## Local package validation

Use a fresh checkout or ensure dist/ contains no old artifacts:

    python -m build
    python -m twine check --strict dist/*
    python scripts/check_distribution.py

No upload commands are included. Do not publish from this checklist.
