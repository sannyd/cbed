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
# The `appID` is the app's bundle id and its Apple team id, joined by
# a dot:
#
#     com.barexamdrills.app.<TEAM_ID>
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
    """The `appID` value: bundle id + team id."""
    bundle_id = getattr(settings, "BUNDLE_ID", "com.barexamdrills.app")
    team_id = getattr(settings, "APPLE_TEAM_ID", "") or ""
    if team_id:
        return f"{bundle_id}.{team_id}"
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
