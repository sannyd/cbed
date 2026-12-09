"""Reconstructed migration file.

The migration `0024_user_current_counseling_section` was applied to the
production database, but its FILE was never committed to the repository.
See the note in `0023_user_current_drafting_section.py` for the full
explanation — this file exists to restore the migration chain so
`manage.py migrate` can run.

The column this migration created IS present in the database (default
51001), so against a database that already has it this file is a no-op.
"""

import cbed.main.consts
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0032_subscriptionplan"),
        ("users", "0023_user_current_drafting_section"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="current_counseling_section",
            field=models.ForeignKey(
                blank=True,
                db_column="current_counseling_section_id",
                default=51001,
                limit_choices_to={"level__name": cbed.main.consts.LevelNames["COUNSELING_SETS"]},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="current_counseling_section",
                to="main.section",
            ),
        ),
    ]
