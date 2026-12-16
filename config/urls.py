from django.conf import settings
from django.conf.urls import url
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.urls import include, path, re_path
from django.views import defaults as default_views
from django.views.generic import RedirectView
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="CBED API",
        default_version="v1",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

AdminSite.site_header = "Bar Exam Drills administration"
AdminSite.site_title = "Bar Exam Drills site admin"
AdminSite.index_title = "Bar Exam Drills administration"

# ---------------------------------------------------------------------------
# Public web surface lockdown (2026-12-05)
# ---------------------------------------------------------------------------
# This host is the API backend for the Bar Exam Drills iOS app - the app
# talks to https://api.barexamdrills.com/api and to nothing else. The web
# pages that used to sit at the root of this host were Cookiecutter
# boilerplate ("Use this document as a way to quick start any new project.")
# plus allauth's signup/login forms, and were reachable by anyone on the
# internet.
#
# The ONLY browser page that has to stay reachable is the password-reset
# confirmation flow: cbed/authentication/serializers.py ->
# ResetPasswordSerializer.save() builds the reset e-mail link with
# reverse("account_reset_password_from_key"), i.e.
#
#     /accounts/password/reset/key/<uidb36>-<key>/
#
# so that prefix is excluded from the redirect below and the student can
# still set a new password from the link in their inbox.
#
# Everything else under /accounts/ (signup, login, logout, e-mail
# management, the "request a reset" form, e-mail confirmation) is redirected
# to the marketing site, so nobody can reach the 500-erroring login form or
# the Cookiecutter pages from this host.
MARKETING_URL = "https://www.barexamdrills.com"

from cbed.users.apple_app_site_association import apple_app_site_association
from cbed.users.views_referral import challenge_page, challenge_redirect

urlpatterns = [
    # V261216 -- the viral referral loop's public web surface.
    #
    # The challenge page is what a shared link points at: it renders an
    # OpenGraph card so a link preview shows an image and a title, and
    # it sends the visitor to the App Store with the referral code in
    # the query string.
    #
    # The AASA file is what tells iOS which links open in the app.  It
    # must be served at the well-known path with no file extension and
    # as application/json.
    path(".well-known/apple-app-site-association", apple_app_site_association),
    path("challenge/<str:code>/", challenge_page),
    path("challenge/<str:code>", challenge_redirect),
    # Redirect the root and about pages to the marketing site.
    path("", RedirectView.as_view(url=MARKETING_URL, permanent=False), name="home"),
    path(
        "about/",
        RedirectView.as_view(url=MARKETING_URL, permanent=False),
        name="about",
    ),
    # Django Admin, use {% url 'admin:index' %}
    path(settings.ADMIN_URL, admin.site.urls),
    # User management
    path("users/", include("cbed.users.urls", namespace="users")),
    # Redirect every allauth web page EXCEPT the password-reset key flow.
    # The negative lookahead keeps /accounts/password/reset/key/... reachable
    # so the reset e-mail link keeps working; allauth's own URL patterns and
    # URL names remain the single source of truth below.
    re_path(
        r"^accounts/(?!password/reset/key/).*$",
        RedirectView.as_view(url=MARKETING_URL, permanent=False),
    ),
    path("accounts/", include("allauth.urls")),
    # Your stuff: custom urls includes go here
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# API URLS
urlpatterns += [
    # API base url
    path("favicon.ico", RedirectView.as_view(url="static/images/favicons/favicon.ico")),
    path("api/", include("config.api_router")),
    path("api/", include("cbed.authentication.urls")),
    url(
        r"^swagger(?P<format>\.json|\.yaml)$",
        schema_view.without_ui(cache_timeout=0),
        name="schema-json",
    ),
    url(
        r"^swagger/$",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
]

if settings.DEBUG:
    # This allows the error pages to be debugged during development, just visit
    # these url in browser to see how these error pages look like.
    urlpatterns += [
        path(
            "400/",
            default_views.bad_request,
            kwargs={"exception": Exception("Bad Request!")},
        ),
        path(
            "403/",
            default_views.permission_denied,
            kwargs={"exception": Exception("Permission Denied")},
        ),
        path(
            "404/",
            default_views.page_not_found,
            kwargs={"exception": Exception("Page not Found")},
        ),
        path("500/", default_views.server_error),
    ]
    if "debug_toolbar" in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns
