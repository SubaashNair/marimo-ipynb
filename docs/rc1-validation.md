# RC1 validation report

Commit c922005b469d8432308b9e2f7b58faf28df06ee1; workflow https://github.com/SubaashNair/marimo-ipynb/actions/runs/47051171359.

All six jobs passed. Python 3.10, 3.11, 3.12 and 3.13 each passed 18 tests, with 84% combined coverage, 168 statements, 20 missed, 92 branches and 19 partial branches. Statement coverage alone is 148/168 (88.1%). Browser: 2 passed, 1 pytest fixture deprecation warning. Wheel and sdist passed build, Twine strict check, clean installation, dependency and rendering smoke checks. Logs also report Node 20 action deprecation; action upgrades remain pending verification. Coverage findings are from the terminal coverage reports in CI job logs; XML archives were listed but not opened.

RC2 adds targeted tests and malformed payload hardening; results pending new CI. No licence, merge, tag or publication approved.
