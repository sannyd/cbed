# Tests for the SSO avatar rule.
#
# V261218.  Google Sign-In used to overwrite a student's own photo
# with the Google profile picture on every sign-in.  The `picture`
# claim now only FILLS IN a missing avatar.
#
# Two cases, and the second is the regression:
#
#   (a) a brand-new Google user gets the Google picture
#   (b) an existing user with their own picture keeps it

from unittest.mock import patch

import pytest

from cbed.authentication.serializers import SSOSerializer

GOOGLE_EMAIL = "sso-avatar-test@example.com"


class _FakeAvatarField:
    """Stands in for the ImageField's `save` so no real file is written.

    The serializer calls `auth_user.avatar.save(name, File(...))`.
    Recording the call is enough to prove whether the provider's
    picture was used -- and it keeps the test off the media volume.
    """

    def __init__(self):
        self.calls = []
        self._value = None

    def __bool__(self):
        # This is what `if auth_user.avatar` evaluates.
        return bool(self._value)

    def save(self, name, content):
        self.calls.append(name)
        self._value = name


def _run_sso(avatar_field):
    """Run the Google SSO create() with the avatar field stubbed out."""

    class _FakeUser:
        pk = 4242
        is_active = True
        name = ""
        username = GOOGLE_EMAIL
        email = GOOGLE_EMAIL
        avatar = avatar_field

        def save(self):
            pass

    fake_user = _FakeUser()

    with patch(
        "cbed.authentication.serializers.SSOService.verify_google_auth",
        return_value=(GOOGLE_EMAIL, "https://lh3.googleusercontent.com/a/pic", "Google Name"),
    ), patch(
        "cbed.authentication.serializers.User.objects.get_or_create",
        return_value=(fake_user, False),
    ), patch(
        "cbed.authentication.serializers.fill_up_profile",
        return_value=None,
    ), patch(
        "cbed.authentication.serializers.urlopen",
    ) as mock_urlopen:
        mock_urlopen.return_value.read.return_value = b"fake-image-bytes"
        SSOSerializer().create(
            {"sso_type": "google", "access_token": "fake-token"}
        )

    return fake_user


@pytest.mark.django_db
def test_new_google_user_gets_google_picture():
    """(a) A new user with no avatar is populated from Google."""
    field = _FakeAvatarField()
    _run_sso(field)
    assert field.calls, "expected the Google picture to be saved for a new user"


@pytest.mark.django_db
def test_existing_user_keeps_own_picture():
    """(b) An existing user's own picture survives a Google sign-in."""
    field = _FakeAvatarField()
    field._value = "avatar_4242_own_picture.jpg"
    _run_sso(field)
    assert not field.calls, (
        "Google sign-in overwrote an existing avatar -- the provider's "
        "picture must only fill in a missing one"
    )
