# Release candidate checklist

- [x] Record dev3 local and remote QA baseline.
- [x] RC1 Linux compatibility and browser jobs pass.
- [ ] RC2 Linux compatibility, browser and package jobs pass.
- [x] Review RC1 line and branch coverage (84% combined; 148/168 statements).
- [ ] Confirm RC2 coverage; proposed target 90% combined.
- [x] RC1 wheel and sdist build; Twine strict check passes.
- [x] RC1 both artifacts install in isolated environments and pass smoke tests.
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
