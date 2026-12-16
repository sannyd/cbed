#
# ReferralView -- the viral referral loop's endpoints.
#
# V261216.
#
#   POST /api/referrals/claim/   -- attach the referrer and count it
#
# The claim is made AFTER the referred student finishes the 10-question
# challenge drill, so a referral only counts once the new student has
# actually done something.  That is also what makes it hard to game:
# a sign-up alone never counts.
#

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from cbed.users.api.referral_serializers import ReferralClaimSerializer

User = get_user_model()


class ReferralClaimView(APIView):
    """`POST /api/referrals/claim/`

    Attaches the referrer to the signed-in student and increments the
    referrer's `successful_referrals`.

    The claim is idempotent.  Re-claiming the same code returns
    `{"claimed": false, ...}` and does NOT increment the counter
    again, so a retry from the app cannot inflate it.
    """

    def post(self, request, *args, **kwargs):
        serializer = ReferralClaimSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        user = request.user
        referrer = serializer.validated_data["referrer"]

        # A student who already has a referrer keeps that one -- a
        # later code does not overwrite the first attribution.
        already_referred = user.referred_by_id is not None
        same_referrer = user.referred_by_id == referrer.pk

        if already_referred and same_referrer:
            # The same code again -- already counted, nothing to do.
            return Response(
                status=status.HTTP_200_OK,
                data={
                    "claimed": False,
                    "already_counted": True,
                    "referrer_code": referrer.referral_code,
                    "successful_referrals": referrer.successful_referrals,
                },
            )

        if already_referred:
            # Already attributed to somebody else.  Keep the original
            # attribution; a student only ever counts once.
            return Response(
                status=status.HTTP_200_OK,
                data={
                    "claimed": False,
                    "already_counted": True,
                    "referrer_code": user.referred_by.referral_code
                    if user.referred_by
                    else "",
                    "successful_referrals": referrer.successful_referrals,
                },
            )

        with transaction.atomic():
            # Re-read the student inside the transaction and re-check,
            # so two simultaneous claims cannot both attach.
            fresh = User.objects.select_for_update().filter(pk=user.pk).first()
            if fresh is None or fresh.referred_by_id is not None:
                return Response(
                    status=status.HTTP_200_OK,
                    data={"claimed": False, "already_counted": True},
                )

            fresh.referred_by = referrer
            fresh.save(update_fields=["referred_by"])

            fresh_referrer = User.objects.select_for_update().filter(pk=referrer.pk).first()
            fresh_referrer.successful_referrals = (
                fresh_referrer.successful_referrals or 0
            ) + 1
            fresh_referrer.save(update_fields=["successful_referrals"])

            return Response(
                status=status.HTTP_200_OK,
                data={
                    "claimed": True,
                    "already_counted": False,
                    "referrer_code": fresh_referrer.referral_code,
                    "successful_referrals": fresh_referrer.successful_referrals,
                    "has_mentor_badge": fresh_referrer.has_mentor_badge,
                },
            )
