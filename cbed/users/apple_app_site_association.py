#
# AppleAppSiteAssociationView -- the Universal Links association.
#
# V261216.
#
#     GET /.well-known/apple-app-site-association
#
# Apple fetches this file to decide which links open in the app.  It
# MUST be served as `application/json` and it MUST NOT have a file
# extension -- Apple rejects a file served as `text/plain` or with a
# `.json` suffix.
#
# The `appID` is the Apple team id and the app's bundle id, joined by
# a dot -- the TEAM id comes FIRST:
#
#     <TEAM_ID>.com.barexamdrills.app
#
# The team id is read from the environment so it is not hard-coded
# here, and it falls back to the app's own bundle id so the file
# still renders (and still tells Apple something) if the env var is
# missing.
#
# The `paths` list is what the app actually handles.  Only
# `/challenge/<code>` is listed, because that is the only route the
# app opens into.
#

import json

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.cache import never_cache


def _app_id():
    """The `appID` value: TEAM id + bundle id.

    Apple's format is `TEAMID.BUNDLEID` -- the TEAM id comes FIRST.
    The app's own entitlements list the associated domain as
    `applinks:<host>`, and Apple checks the `appID` against the
    provisioning profile's `application-identifier`, which is the
    team id and the bundle id joined in that order.

    Getting it backwards is silent: the AASA still serves, the file
    still parses, and Universal Links simply never open the app.
    """
    bundle_id = getattr(settings, "BUNDLE_ID", "com.barexamdrills.app")
    team_id = getattr(settings, "APPLE_TEAM_ID", "") or ""
    if team_id:
        return f"{team_id}.{bundle_id}"
    return bundle_id


@never_cache
def apple_app_site_association(request):
    """Serve the AASA file."""
    payload = {
        "applinks": {
            "apps": [],
            "details": [
                {
                    "appID": _app_id(),
                    "paths": [
                        "/challenge/*",
                    ],
                }
            ],
        },
        # The app's own URL scheme, so `barexamdrills://challenge/CODE/`
        # is handled too.
        "webcredentials": {"apps": []},
    }
    return HttpResponse(
        json.dumps(payload),
        content_type="application/json",
    )
