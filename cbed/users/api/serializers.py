import datetime
import json

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from inapppy import AppStoreValidator, InAppPyValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from cbed.transactions.models import MemberPlanChoices, Transaction
from cbed.users.avatar_names import save_custom_avatar

User = get_user_model()


class UserInfoSerializer(serializers.ModelSerializer):
    # Per-section NextGen FK ids. Each names the user's current section in
    # that pipeline; the iOS scoreboard reads them when a non-MBE chip is
    # selected so each row's level label matches the chip's subject.
    # The wire names match `current_<section>` (no `_id` suffix), matching
    # the legacy ProfileInfoM contract in the iOS app.
    current_mixed_mbe_section = serializers.IntegerField(
        source="current_mixed_mbe_section_id", read_only=True)
    current_drafting_section = serializers.IntegerField(
        source="current_drafting_section_id", read_only=True)
    current_counseling_section = serializers.IntegerField(
        source="current_counseling_section_id", read_only=True)
    current_ng_spt_section = serializers.IntegerField(
        source="current_ng_spt_section_id", read_only=True)
    current_ng_lrpt_section = serializers.IntegerField(
        source="current_ng_lrpt_section_id", read_only=True)
    # NG MCQ sections — aliased to drop the `_id` suffix so iOS
    # `ProfileInfoM` CodingKeys decode without throwing on missing key.
    current_ng_mcq_1_choice_section = serializers.IntegerField(
        source="current_ng_mcq_1_choice_section_id", read_only=True)
    current_ng_mcq_2_choice_section = serializers.IntegerField(
        source="current_ng_mcq_2_choice_section_id", read_only=True)
    # Email & Zoom package flag (alias for `is_tutor`). The iOS Settings
    # screen reads this to decide whether to expose essay/mpt counters.
    is_email_zoom = serializers.BooleanField(source="is_tutor", read_only=True)

    # 2026-12-09 — the server-side copy of the Settings screen's
    # "Exam location". The client pushes it here so the backend can
    # DETECT the NextGen cohort instead of relying only on the admin
    # flag.
    exam_location = serializers.CharField(
        max_length=64, required=False, allow_blank=True)

    # The DERIVED NextGen cohort flag: True when the exam location is
    # "NextGen" OR the admin flag `is_nextgen` is set. Read-only, so a
    # client cannot force itself onto the NextGen leaderboards.
    is_nextgen = serializers.BooleanField(
        source="is_nextgen_cohort", read_only=True)
    # V261216 -- the viral referral loop.
    #
    # `referral_code` is the student's own shareable code, and the iOS
    # app puts it in every share link.  `successful_referrals` is how
    # many people they have brought in, and `has_mentor_badge` is
    # whether that is at least one -- it earns the gold aura avatar
    # style and the Mentor badge on the Scoreboard.
    #
    # `has_mentor_badge` is a model property, so it is exposed as a
    # plain read-only field rather than a method.
    referral_code = serializers.CharField(read_only=True)
    successful_referrals = serializers.IntegerField(read_only=True)
    has_mentor_badge = serializers.BooleanField(read_only=True)

    # Resolved section names. Mirrors the per-section FK columns above:
    # each SerializerMethodField reads the FK and pulls Section.name.
    current_drafting_section_name = serializers.SerializerMethodField()
    current_counseling_section_name = serializers.SerializerMethodField()
    current_ng_spt_section_name = serializers.SerializerMethodField()
    current_ng_lrpt_section_name = serializers.SerializerMethodField()
    current_ng_mcq_1_choice_section_name = serializers.SerializerMethodField()
    current_ng_mcq_2_choice_section_name = serializers.SerializerMethodField()

    def _section_name(self, user, attr):
        section = getattr(user, attr, None)
        if section is None:
            return None
        return getattr(section, "name", None) or str(section)

    def get_current_drafting_section_name(self, user):
        return self._section_name(user, "current_drafting_section")

    def get_current_counseling_section_name(self, user):
        return self._section_name(user, "current_counseling_section")

    def get_current_ng_spt_section_name(self, user):
        return self._section_name(user, "current_ng_spt_section")

    def get_current_ng_lrpt_section_name(self, user):
        return self._section_name(user, "current_ng_lrpt_section")

    def get_current_ng_mcq_1_choice_section_name(self, user):
        return self._section_name(user, "current_ng_mcq_1_choice_section")

    def get_current_ng_mcq_2_choice_section_name(self, user):
        return self._section_name(user, "current_ng_mcq_2_choice_section")

    class Meta:
        model = User
        fields = [
            # V11.3: expose the account id. The iOS Profile/Update Account
            # screen displays it as "User ID: <id>", and the same value is
            # pushed to Firebase Analytics via Analytics.setUserID(). It was
            # previously absent from this list, so ProfileInfoM.id decoded
            # as nil and the Firebase attribution never fired.
            "id",
            "email",
            "avatar",
            "name",
            "state",
            "phone_number",
            "member_plan",
            "member_plan_simple",
            "membership",
            "last_section_name",
            "points",
            "is_tutor",
            "essay_count",
            "mpt_count",
            "current_mixed_mbe_section",
            "current_drafting_section",
            "current_counseling_section",
            "current_ng_spt_section",
            "current_ng_lrpt_section",
            "current_ng_mcq_1_choice_section",
            "current_ng_mcq_2_choice_section",
            "current_drafting_section_name", "current_counseling_section_name",
            "current_ng_spt_section_name", "current_ng_lrpt_section_name",
            "current_ng_mcq_1_choice_section_name", "current_ng_mcq_2_choice_section_name",
            "is_email_zoom",
            "exam_location",
            "is_nextgen",
            # V261216 -- the viral referral loop.  These MUST be listed
            # here or DRF drops them from the response entirely and the
            # iOS app never sees them.
            "referral_code",
            "successful_referrals",
            "has_mentor_badge",
        ]


class UserUpdateInfoSerializer(serializers.ModelSerializer):
    # 2026-12-09 — the Settings screen's "Exam location". The client
    # pushes it when the student changes it; `User.save()` then
    # auto-syncs the NextGen cohort flag from it.
    exam_location = serializers.CharField(
        max_length=64, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "avatar",
            "name",
            "state",
            "phone_number",
            "essay_count",
            "mpt_count",
            "exam_location",
        ]

    def update(self, instance, validated_data):
        # V261219 -- store a student's own upload under an owner-tagged
        # name (avatar_custom_<pk>_<token>) instead of the default
        # avatar_<random>.jpg.  The file is popped out of validated_data
        # so the model is not written twice.
        avatar_file = validated_data.pop("avatar", None)
        instance = super().update(instance, validated_data)
        if avatar_file is not None:
            save_custom_avatar(instance, avatar_file)
        return instance


class ReceiptSerializer(serializers.Serializer):
    receipt_data = serializers.CharField()

    def update(self, instance, validated_data):
        pass

    def validate_receipt_data(self, value):
        try:
            validator = AppStoreValidator(
                settings.BUNDLE_ID,
                auto_retry_wrong_env_request=settings.AUTO_RETRY_WRONG_ENV_REQUEST,
            )

            result = validator.validate(value, None, exclude_old_transactions=True)

            if in_app := result["receipt"]["in_app"]:
                in_app = sorted(in_app, key=lambda k: k["purchase_date_ms"])
                last_purchase = in_app[-1]
                product_id = last_purchase["product_id"]
                transaction_id = last_purchase["transaction_id"]
                if Transaction.objects.filter(ref=transaction_id).first():
                    raise ValidationError("Purchase existed!")

                user = self.context["request"].user
                user.member_plan = product_id
                now = timezone.now()
                if product_id == MemberPlanChoices.BABY_BAR_JUNE:
                    membership = now.replace(day=30, month=6)
                elif product_id == MemberPlanChoices.TEST:
                    membership = now.replace(day=30, month=10)
                elif product_id == MemberPlanChoices.BABY_BAR_OCT:
                    membership = now.replace(day=30, month=10)
                elif product_id == MemberPlanChoices.PRO_BAR_FEB:
                    membership = now.replace(day=28, month=2)
                elif product_id == MemberPlanChoices.PRO_BAR_JULY:
                    membership = now.replace(day=30, month=7)
                else:
                    raise ValidationError("Not supported product")

                # V261216 -- the viral referral loop's attribution.
                #
                # The referral code and the campaign come from the
                # request: the app sends the code it was launched with,
                # so the purchase is attributed to the student who
                # referred this one even if the referred student never
                # finished the challenge drill.
                referral_code = (
                    self.context["request"].data.get("referral_code", "") or ""
                ).strip().upper()[:8]
                campaign = (
                    self.context["request"].data.get("campaign", "") or ""
                ).strip()[:64]

                Transaction.objects.create(
                    user=user,
                    product=product_id,
                    ref=transaction_id,
                    info=json.dumps(result, indent=4),
                    referral_code=referral_code,
                    campaign=campaign,
                )

                if membership < now:
                    membership += datetime.timedelta(days=366)

                user.membership = membership
                user.save()

                return f"Buy successful {user.get_member_plan_display()} to {user.membership.date()}"
            raise ValidationError("No purchase found")
        except InAppPyValidationError as e:
            raise ValidationError(e)

    def create(self, validated_data):
        return validated_data
