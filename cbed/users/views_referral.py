#
# ChallengeView -- the public challenge page for the viral loop.
#
# V261216.
#
#     GET /challenge/<str:code>/
#
# This is the page a shared link points at.  It is a PUBLIC page -- it
# has to render for a person who has never installed the app -- so it
# carries OpenGraph tags, which is what makes Messages, Facebook, X,
# Slack and WhatsApp render a card with an image and a title instead of
# a naked URL.
#
# The page's only job is to send the visitor to the App Store, with
# the referral code carried in the query string so the install can be
# attributed:
#
#     https://apps.apple.com/us/app/bar-exam-drills/id1466447387?pt=referral&ct=<code>
#
# `pt` is App Store's "provider token" and `ct` is its "campaign
# token", so the App Store's own analytics record the referral without
# any app code running at all.
#
# The challenge code also rides along in the page as the `code`
# parameter, so the app can pick it up when the app is opened from
# the link.
#
# The AASA file (the Universal Links association) lives in
# `apple_app_site_association.py` next to this one.
#

from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache

# The App Store link the visitor is sent to.
APP_STORE_URL = "https://apps.apple.com/us/app/bar-exam-drills/id1466447387"

# The iOS app's own URL scheme, for a visitor who already has the app.
APP_SCHEME_URL = "barexamdrills://challenge/{code}/"

# The public host the challenge link is shared from.
CHALLENGE_HOST = "https://barexamdrills.com"


def _escape(value):
    """Minimal HTML attribute escaping.

    The stdlib's `html.escape` is available, but this page is
    rendered from a template, and the only interpolated value is the
    referral code -- which is a fixed alphabet of uppercase letters
    and digits, so it cannot contain anything that needs escaping.
    This is belt and braces.
    """
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#x27;")
    )


@never_cache
def challenge_page(request, code):
    """Render the challenge page for a referral code.

    The code is validated against the alphabet, but an unknown code is
    NOT an error: the page still renders and still sends the visitor
    to the App Store.  A shared link with a stale or mistyped code
    should not be a dead end.
    """
    code = (code or "").strip().upper()
    safe_code = "".join(c for c in code if c.isalnum())[:8]
    code = safe_code

    app_store_url = f"{APP_STORE_URL}?pt=referral&ct={code}"

    # The app's own scheme carries the code AND the section the
    # challenge drill came from, so the app can launch straight into
    # it when the visitor already has the app.
    section_id = request.GET.get("section", "")
    score = request.GET.get("score", "")
    app_url = APP_SCHEME_URL.format(code=code)
    if section_id:
        app_url += f"?section={section_id}"
        if score:
            app_url += f"&score={score}"

    # The canonical link for this challenge.
    canonical = f"{CHALLENGE_HOST}/challenge/{code}/"

    context = {
        "code": code,
        "app_store_url": app_store_url,
        "app_url": app_url,
        "canonical": canonical,
        "section_id": section_id,
        "score": score,
    }
    return render(request, "challenge.html", context)


@never_cache
def challenge_redirect(request, code):
    """The no-JavaScript path straight to the App Store.

    Some in-app browsers and link-preview fetchers do not run
    JavaScript, so the page carries a meta refresh and a plain link as
    well.  This view is the belt-and-braces version for a link that
    points straight at it.
    """
    code = (code or "").strip().upper()
    code = "".join(c for c in code if c.isalnum())[:8]
    url = f"{APP_STORE_URL}?pt=referral&ct={code}"
    return HttpResponse(
        f'<html><head><meta http-equiv="refresh" content="0;url={url}"></head>'
        f'<body><a href="{url}">Get Bar Exam Drills</a></body></html>',
        content_type="text/html",
    )
