# App-specific camera and audio permissions

The [complete December 26 guide](../../docs/DECEMBER-26-DEVICE-PERMISSIONS.md)
explains the observed TCC denial, exact six-grant scope, Intel build,
owner-consented application, Settings/capture checks, revocation and cleanup.

- [Exact physically executed source](reference/app-device-consent-physical.m)
  pins the original UID-501, three-app test.
- [consent.m](consent.m) is the app-scoped public version, with additional
  console-user, explicit-consent and `26B131` guards.
- [manage.py](manage.py) builds locally, performs a read-only check, or applies
  one named app's two permissions with temporary helper privilege and cleanup.
- [NOTICE](NOTICE.md) gives the technique/reference attribution and source hash.
- [Physical evidence](../../evidence/device-permissions-x299-26b131.json)
  distinguishes the executed reference from offline public-wrapper checks.

No generated helper binary is stored here. Run without sudo. `--check`
does not grant access. `--grant` requires the owner's explicit authorization
and `--owner-consent`; there is no all-app or arbitrary-service mode.
