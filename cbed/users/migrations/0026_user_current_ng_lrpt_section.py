"""Reconstructed migration file.

The migration `0026_user_current_ng_lrpt_section` was applied to the
production database, but its FILE was never committed to the repository.
See the note in `0023_user_current_drafting_section.py` for the full
explanation — this file exists to restore the migration chain so
`manage.py migrate` can run. `0027_auto_20260914_2117` depends on this
migration by name, so the chain is broken without it.

The column this migration created IS present in the database (default
54001), so against a database that already has it this file is a no-op.
"""

import cbed.main.consts
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0032_subscriptionplan"),
        ("users", "0025_user_current_ng_spt_section"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="current_ng_lrpt_section",
            field=models.ForeignKey(
                blank=True,
                db_column="current_ng_lrpt_section_id",
                default=54001,
                limit_choices_to={"level__name": cbed.main.consts.LevelNames["LRPTS"]},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="current_ng_lrpt_section",
                to="main.section",
            ),
        ),
    ]
