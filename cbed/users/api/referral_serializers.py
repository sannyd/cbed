#
# ReferralClaimSerializer -- the viral referral loop's claim step.
#
# V261216.  A student who arrives through a referral link gets the
# 10-question CHALLENGE drill.  When they finish it, the app POSTs
# the claim here so the referral is recorded.
#
# The claim is what ATTACHES the referrer:
#
#   * the code is looked up, and the referrer must exist
#   * a student cannot refer themselves
#   * a referral counts only ONCE per (referrer, referred) pair
#   * the referred student's `referred_by` is set, and the referrer's
#     `successful_referrals` goes up by one
#
# The claim is idempotent: a second claim for the same pair returns
# the same "already counted" answer and does NOT double-count, so a
# retry from the app (a flaky network, a double tap) cannot inflate
# the counter.
#

from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class ReferralClaimSerializer(serializers.Serializer):
    """The body of `POST /api/referrals/claim/`."""

    # The code the student arrived with, e.g. "ABCD2345".
    code = serializers.CharField(max_length=8, min_length=8)

    # The section the challenge drill came from.
    section_id = serializers.IntegerField(required=False, allow_null=True)

    # The student's score on the challenge drill.
    score = serializers.IntegerField(required=False, allow_null=True)

    def validate_code(self, value):
        # Normalise to uppercase and strip spaces, so a code the
        # student typed or read off a card still works.
        code = (value or "").strip().upper()
        if not code:
            raise serializers.ValidationError("A referral code is required.")
        return code

    def validate(self, attrs):
        code = attrs["code"]
        request = self.context.get("request")
        user = getattr(request, "user", None)

        if user is None or not user.is_authenticated:
            raise serializers.ValidationError("You must be signed in to claim a referral.")

        referrer = User.objects.filter(referral_code=code).first()
        if referrer is None:
            raise serializers.ValidationError("That referral code is not valid.")

        if referrer.pk == user.pk:
            raise serializers.ValidationError("You cannot use your own referral code.")

        attrs["referrer"] = referrer
        return attrs
