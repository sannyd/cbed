"""Reconstructed migration file.

The migration `0023_user_current_drafting_section` was applied to the
production database, but its FILE was never committed to the repository.
That left the migration graph broken: `0027_auto_20260914_2117` depends on
`0026_user_current_ng_lrpt_section`, which depends on 0025, 0024, 0023 —
none of which existed on disk. `manage.py migrate` refused to run at all
with `NodeNotFoundError: Migration users.0027_... dependencies reference
nonexistent parent node ('users', '0026_user_current_ng_lrpt_section')`.

The columns these migrations created ARE present in the database (with the
defaults below), so these files are no-ops against a database that already
has them: Django records them as applied and moves on.

This file was reconstructed to restore the migration chain. The field
definitions mirror the model definitions in `cbed/users/models.py`.
"""

import cbed.main.consts
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0032_subscriptionplan"),
        ("users", "0022_user_current_mixed_mbe_section"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="current_drafting_section",
            field=models.ForeignKey(
                blank=True,
                db_column="current_drafting_section_id",
                default=50001,
                limit_choices_to={"level__name": cbed.main.consts.LevelNames["DRAFTING_SETS"]},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="current_drafting_section",
                to="main.section",
            ),
        ),
    ]
