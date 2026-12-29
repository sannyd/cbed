#
# V261219 -- custom avatar uploads must carry the owner's pk on the
# stored filename.
#
# The iOS app posts the photo as a multipart part named "avatar" with
# `fileName: avatar.jpg`, so before this the object in GCS was named
# `avatar_<random>.jpg` -- exactly the same naming shape as every other
# student's upload, with nothing tying it to its owner.  That is why the
# 2026-12 SQL review could not tell, for a user whose avatar had been
# overwritten by Google, which orphaned object in the bucket had been
# their own photo: 1,642 custom uploads, no user id anywhere.
#
# Custom uploads are now stored as
#
#     avatar_custom_<pk>_<token>.<ext>
#
# The provider download (/sso/, which names its file `avatar_<pk>`) is
# deliberately left on its own prefix so the two can still be told apart:
# anything with the `avatar_custom_` prefix came from the student.
#
import os

from django.utils.crypto import get_random_string

CUSTOM_AVATAR_PREFIX = "avatar_custom_"


def custom_avatar_filename(user, filename):
    """`avatar_custom_<pk>_<token>.<ext>` for this user's upload.

    The extension is kept from what the client sent, lowercased, and
    defaults to `.jpg` (the app's mime type is image/jpg).
    """
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".heic", ".webp"}:
        ext = ".jpg"
    token = get_random_string(7)
    return f"{CUSTOM_AVATAR_PREFIX}{user.pk}_{token}{ext}"


def save_custom_avatar(user, avatar_file):
    """Store an uploaded avatar under the owner-tagged name.

    Called with the UploadedFile popped out of validated_data, so this
    is the only write: the field is not saved twice and no `.jpg`
    original is left behind in the bucket.
    """
    name = custom_avatar_filename(user, getattr(avatar_file, "name", ""))
    user.avatar.save(name, avatar_file, save=True)
    return name
