#
# V261216 -- the viral referral loop's attribution on purchases.
#
# Two columns on `transactions_transaction`:
#
#   referral_code -- the code of the student who referred the BUYER
#   campaign      -- the campaign the purchase came from
#
# Both are blank by default, so an existing purchase row (and an
# ordinary purchase with no referral) is unaffected.
#

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("transactions", "0003_transaction_is_refunded"),
    ]

    operations = [
        migrations.AddField(
            model_name="transaction",
            name="referral_code",
            field=models.CharField(blank=True, default="", max_length=8),
        ),
        migrations.AddField(
            model_name="transaction",
            name="campaign",
            field=models.CharField(blank=True, default="", max_length=64),
        ),
    ]
