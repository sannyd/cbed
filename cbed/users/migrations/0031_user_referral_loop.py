#
# V261216 -- the viral referral loop.
#
# Three new columns on `users_user`:
#
#   referral_code       -- the student's own 8-character shareable code
#   referred_by         -- who referred this student
#   successful_referrals -- how many students this one has referred
#
# The `referral_code` column is NOT NULL and UNIQUE, so it cannot be
# added empty.  It is added as NULL first, backfilled, and then made
# NOT NULL -- that is the only way to add a unique, non-null text
# column to a table that already has rows.
#
# The backfill uses the same generator the model uses: 8 characters
# from the alphabet that excludes the characters people misread aloud
# (0/O, 1/I/L).  The codes are checked for uniqueness inside the
# backfill loop, so two students never share a code.
#

from django.db import migrations, models
import django.db.models.deletion

# The alphabet for a referral code: uppercase letters and digits, minus
# the characters people read aloud wrongly (0/O, 1/I/L).
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

CODE_LENGTH = 8


def _unique_code(existing):
    """Return a code that is not already in `existing`."""
    import secrets

    for _ in range(200):
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        if code not in existing:
            return code
    raise RuntimeError("Could not generate a unique referral code.")


def backfill_referral_codes(apps, schema_editor):
    """Give every existing user a unique referral code."""
    User = apps.get_model("users", "User")

    # The codes already handed out, so the generator never collides
    # with a row it has already passed.
    taken = set()

    for user in User.objects.all().order_by("pk").iterator():
        code = user.referral_code
        if not code or code in taken:
            code = _unique_code(taken)
        taken.add(code)
        # `update` rather than `save` so the model's save() override
        # (which would try to generate a code itself) is not involved.
        User.objects.filter(pk=user.pk).update(referral_code=code)


def noop(apps, schema_editor):
    """The reverse of the backfill: the codes are simply dropped."""


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0030_user_exam_location"),
    ]

    operations = [
        # ── 1. add the columns as nullable, so the table can be
        #    backfilled before the NOT NULL is enforced.
        migrations.AddField(
            model_name="user",
            name="referral_code",
            # No `db_index` here on purpose.  On PostgreSQL, Django
            # creates TWO indexes for a `db_index=True` varchar: the
            # plain btree AND a `varchar_pattern_ops` "_like" index.
            # Adding the field with `db_index=True` and then altering
            # it to `unique=True` makes the ALTER try to create that
            # "_like" index a second time, and Postgres rejects it
            # with `relation ... already exists`.
            #
            # The final AlterField below adds `unique=True`, which
            # creates the unique index that the referral lookup
            # actually uses.
            field=models.CharField(max_length=8, null=True),
        ),
        migrations.AddField(
            model_name="user",
            name="referred_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="referrals",
                to="users.user",
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="successful_referrals",
            field=models.IntegerField(default=0),
        ),
        # ── 2. backfill a unique code for every existing user.
        migrations.RunPython(backfill_referral_codes, noop),
        # ── 3. now that every row has a code, make it NOT NULL and
        #    UNIQUE.  `unique=True` also creates the unique index.
        migrations.AlterField(
            model_name="user",
            name="referral_code",
            # `db_index` is dropped here: `unique=True` already creates
            # a unique index on the column, and keeping `db_index=True`
            # as well would ask Postgres for a second, redundant
            # btree index on top of it.
            field=models.CharField(max_length=8, unique=True),
        ),
    ]
