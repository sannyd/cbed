"""Add the server-side copy of the Settings screen's "Exam location".

The iOS app has always kept this in UserDefaults (`Storage.examLocation`),
so the server had no way to know which students are on the NextGen
curriculum. This column is the server-side copy, and `User.save()`
auto-syncs the NextGen cohort flag from it.
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0029_user_is_nextgen"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="exam_location",
            field=models.CharField(blank=True, default="", max_length=64),
        ),
    ]
