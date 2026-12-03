# Stable 0.2.0 release checklist

- [x] RC2 remote CI: six jobs passed.
- [x] RC2 Python 3.13: 40 non-browser tests, 99% combined coverage, 168/168 statements.
- [x] RC2 browser and distribution jobs passed.
- [x] User confirmed macOS isolated editable import after removing hidden flags, benchmark rendering, and real notebook rendering from another working directory.
- [x] Owner approved MIT licence and 90% coverage enforcement.
- [x] Add macOS uv CI and independent import checks; remove pytest path injection.
- [x] Update version and distribution smoke-test expectation to 0.2.0.
- [ ] Verify final stable CI, including macOS and coverage gate.
- [ ] Review security limitations and remaining dependency warnings.
- [ ] Approve merge and private release tag separately.
- [ ] Verify PyPI name availability before any future publication.

Repository remains private. No PyPI upload is authorized. Build locally with python -m build, python -m twine check --strict dist/*, and python scripts/check_distribution.py in a clean checkout.
