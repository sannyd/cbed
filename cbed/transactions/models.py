from django.contrib.auth import get_user_model
from django.db import models
from model_utils.models import TimeStampedModel

from cbed.transactions.enums import MemberPlanChoices

User = get_user_model()


class Transaction(TimeStampedModel):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="transactions"
    )
    product = models.CharField(max_length=128, choices=MemberPlanChoices.choices)
    ref = models.CharField(max_length=512, unique=True)
    info = models.TextField()
    is_refunded = models.BooleanField(default=False)
    # V261216 -- the viral referral loop.
    #
    # `referral_code` is the code of the student who referred the
    # BUYER, and `campaign` is the campaign the purchase came from.
    # They are recorded on the transaction so a purchase can be
    # attributed to the referral loop after the fact, even if the
    # attribution code was never attached to the user's profile.
    referral_code = models.CharField(max_length=8, blank=True, default="")
    campaign = models.CharField(max_length=64, blank=True, default="")

class AppStoreRawTransaction(TimeStampedModel):
    uuid = models.CharField(max_length=128, unique=True)
    json = models.JSONField()
    raw = models.TextField()
