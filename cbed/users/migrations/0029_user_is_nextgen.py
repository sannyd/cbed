from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0028_user_login_ip_capture"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="is_nextgen",
            field=models.BooleanField(default=False),
        ),
    ]
