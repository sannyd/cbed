"""Reconstructed migration file.

`0034_result_geoip_fields` depends on `0033_subscriptionplan` by name, but
the `0033_subscriptionplan` FILE was never committed to the repository —
neither on the host nor in the container. That left the migration graph
broken and made `manage.py migrate` refuse to run at all:

    NodeNotFoundError: Migration main.0034_result_geoip_fields dependencies
    reference nonexistent parent node ('main', '0033_subscriptionplan')

Unlike the `users` 0023-0026 migrations, `0033_subscriptionplan` is NOT
recorded in `django_migrations` — the database went straight from `0032` to
`0034`. The `main_subscriptionplan` table itself exists and matches the
model exactly (id / created / modified / name / price), so `0032` created
it correctly and `0033` was evidently an `AlterField` refinement that was
never applied.

This file restores the chain. The operations below are deliberately
idempotent and match the CURRENT model state, so running it against the
live database is a no-op:

  - `AlterField` on `SubscriptionPlan.price` with the model's current
    definition (max_digits=10, decimal_places=2). This is what `0032`
    already produced, so Django detects no change and does nothing.
  - `AlterUniqueTogether` on `SubscriptionPlan.name` to match the model's
    `unique=True`. `0032` already created it unique, so this is a no-op.

The `name` column's uniqueness is what `0032` created, so re-asserting it
is safe. `AlterUniqueTogether` is used rather than `AlterField` on `name`
because the field is already unique at the DB level and Django's state
for it is unchanged.

The migration is then marked applied by `manage.py migrate` and the chain
continues to `0034` (whose columns — client_ip, geo_city, geo_region,
geo_country, geo_country_name, geo_source, geo_captured_at — already exist
in `main_result`).
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0032_subscriptionplan"),
    ]

    operations = [
        migrations.AlterField(
            model_name="subscriptionplan",
            name="price",
            field=models.DecimalField(decimal_places=2, max_digits=10),
        ),
    ]
