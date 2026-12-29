# Tests for the owner-tagged custom avatar filename.
#
# V261219.  Custom uploads used to be stored as `avatar_<random>.jpg`
# (the client sends `fileName: avatar.jpg`), the same shape as every
# other student's upload, so an orphaned object in GCS could not be
# tied to its owner.  They are now `avatar_custom_<pk>_<token>.<ext>`.
#
# Written with `unittest` (not pytest) so they run under
# `manage.py test` in the production image:
#
#   docker compose -f production.yml run --rm --no-deps django \
#     python manage.py test tests.test_custom_avatar_name

from django.test import SimpleTestCase

from cbed.users.avatar_names import (
    CUSTOM_AVATAR_PREFIX,
    custom_avatar_filename,
)


class _User:
    pk = 4242


class CustomAvatarNameTests(SimpleTestCase):
    def test_name_carries_the_owner_pk(self):
        name = custom_avatar_filename(_User(), "avatar.jpg")
        self.assertTrue(name.startswith("avatar_custom_4242_"), name)
        self.assertTrue(name.endswith(".jpg"), name)

    def test_defaults_to_jpg_for_a_suspicious_extension(self):
        name = custom_avatar_filename(_User(), "payload.phtml")
        self.assertTrue(name.endswith(".jpg"), name)

    def test_keeps_a_real_extension(self):
        name = custom_avatar_filename(_User(), "photo.PNG")
        self.assertTrue(name.endswith(".png"), name)

    def test_two_uploads_do_not_collide(self):
        a = custom_avatar_filename(_User(), "avatar.jpg")
        b = custom_avatar_filename(_User(), "avatar.jpg")
        self.assertNotEqual(a, b)

    def test_prefix_is_distinct_from_the_provider_download(self):
        # the SSO path names its file avatar_<pk>; custom uploads must
        # stay distinguishable from it.
        name = custom_avatar_filename(_User(), "avatar.jpg")
        self.assertTrue(name.startswith(CUSTOM_AVATAR_PREFIX))
        self.assertFalse(name.startswith("avatar_4242_"), name)
