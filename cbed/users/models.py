from django.contrib.auth.models import AbstractUser
from django.db.models import (
    SET_NULL,
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKey,
    GenericIPAddressField,
    ImageField,
    Sum, IntegerField,
)
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from phonenumber_field.modelfields import PhoneNumberField

from cbed.main.consts import LevelNames
from cbed.main.enums import MemberPlanSimple
from cbed.transactions.enums import MemberPlanChoices


# The exam-location value that means "this student is on the NextGen
# curriculum". Mirrors the iOS `ExamLocation.nextGen` raw value
# ("NextGen") in SettingViewController.swift -- the client sends the raw
# value, so the server matches on exactly that string.
NEXTGEN_EXAM_LOCATION = "NextGen"


def is_nextgen_location(location):
    """True when an exam-location string means the NextGen curriculum.

    Trims surrounding whitespace and compares case-insensitively, so
    "NextGen", "nextgen" and " NextGen " all count, while "MPRE",
    "UBE JX", "" and None do not.
    """
    return (location or "").strip().lower() == NEXTGEN_EXAM_LOCATION.lower()


class User(AbstractUser):
    name = CharField(_("Name of User"), blank=True, max_length=255)
    avatar = ImageField(null=True, blank=True)
    state = CharField(max_length=64, default="")
    phone_number = PhoneNumberField(default="")
    member_plan = CharField(
        max_length=128,
        choices=MemberPlanChoices.choices,
        default=MemberPlanChoices.FREE,
    )
    membership = DateTimeField(default=timezone.now)
    # V261216 -- the viral referral loop.
    #
    # `referral_code` is the student's own shareable code: 8 uppercase
    # characters, unique, and NOT NULL so a code always exists.
    #
    # `referred_by` points at the student who referred THIS one.  It is
    # set when the referred student finishes the 10-question challenge
    # drill, not when they sign up -- so a referral only counts once
    # the new student has actually done something.
    #
    # `successful_referrals` counts how many referred students have
    # completed that drill.  It is the number that earns the Mentor
    # badge and the gold aura avatar style.
    # `unique=True` already creates a unique index, so there is no
    # `db_index` here -- a second, redundant btree index on top of
    # the unique one buys nothing.
    referral_code = CharField(max_length=8, unique=True)
    referred_by = ForeignKey(
        "self",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        related_name="referrals",
    )
    successful_referrals = IntegerField(default=0)
    current_mbe_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.MBE_LEVEL_DRILLS},
        related_name="current_mbe_section",
    )
    current_fl_mcq_drill = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.FL_MCQ_DRILLS},
        related_name="current_fl_mcq_drill",
    )
    current_ca_mcq_drill = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.CA_MCQ_DRILLS},
        related_name="current_ca_mcq_drill",
    )
    current_mpre_drill = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.MPRE_DRILLS},
        related_name="current_mpre_drill",
    )
    current_ng_mcq_1_choice_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.NG_MCQ_1_CHOICE},
        related_name="current_ng_mcq_1_choice_section",
        db_column="current_ng_mcq_1_choice_section_id",
    )
    current_ng_mcq_2_choice_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.NG_MCQ_2_CHOICE},
        related_name="current_ng_mcq_2_choice_section",
        db_column="current_ng_mcq_2_choice_section_id",
    )
    current_drafting_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.DRAFTING_SETS},
        related_name="current_drafting_section",
        db_column="current_drafting_section_id",
    )
    current_counseling_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.COUNSELING_SETS},
        related_name="current_counseling_section",
        db_column="current_counseling_section_id",
    )
    current_ng_spt_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.STANDARD_PERF_TASKS},
        related_name="current_ng_spt_section",
        db_column="current_ng_spt_section_id",
    )
    current_ng_lrpt_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.LRPTS},
        related_name="current_ng_lrpt_section",
        db_column="current_ng_lrpt_section_id",
    )
    current_mixed_mbe_section = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.MIXED_MBE_SETS},
        related_name="current_mixed_mbe_section",
        db_column="current_mixed_mbe_section_id",
    )
    current_agency_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.AGENCY_LEVEL},
        related_name="current_agency_level",
    )
    current_partnerships_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.PARTNERSHIPS_LEVEL},
        related_name="current_partnerships_level",
    )
    current_corps_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.CORPS_LEVEL},
        related_name="current_corps_level",
    )
    current_conflicts_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.CONFLICTS_LEVEL},
        related_name="current_conflicts_level",
    )

    current_fam_law_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.FAM_LAW_LEVEL},
        related_name="current_fam_law_level",
    )
    current_trusts_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.TRUSTS_LEVEL},
        related_name="current_trusts_level",
    )
    current_wills_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.WILLS_LEVEL},
        related_name="current_wills_level",
    )
    current_sec_trans_level = ForeignKey(
        "main.Section",
        blank=True,
        null=True,
        on_delete=SET_NULL,
        limit_choices_to={"level__name": LevelNames.SEC_TRANS_LEVEL},
        related_name="current_sec_trans_level",
    )
    is_unlock_essay_pt = BooleanField(default=False)
    first_name = None  # type: ignore
    last_name = None  # type: ignore
    is_tutor = BooleanField(default=False)
    is_tutor_for_bed = BooleanField(default=False)
    # 2026-12-09 — NextGen cohort flag.
    #
    # Marks a user as enrolled in the NextGen curriculum (NG 1-Choice /
    # NG 2-Choice MCQ, IQS Drafting / Counseling, SPT, LRPT) rather than
    # the legacy MBE drill track.
    #
    # This flag drives the Scoreboard leaderboards:
    #   - The NG 1-Choice / NG 2-Choice tabs show ONLY NextGen users, so
    #     legacy MBE students do not clutter those leaderboards.
    #   - The MBE tab EXCLUDES NextGen users, so a NextGen student who
    #     never touched the legacy MBE track does not appear there with a
    #     meaningless MBE level.
    #   - The Essays / M/PTs tabs and the Email & Zoom tab keep everyone,
    #     because NextGen students still log integrated questions as
    #     essays and still complete performance tests.
    #
    # It is a standalone boolean on purpose: it must NOT require the user
    # to fill in any legacy profile field (no `current_mbe_section`, no
    # `last_section_name`), so a NextGen student can be flagged purely by
    # an admin action.
    # 2026-12-09 — DERIVED from `exam_location` (see `save()`). Do not
    # set this by hand: it is recomputed on every save.
    is_nextgen = BooleanField(
        default=False,
        help_text=(
            "Derived from Exam location: True when it is \"NextGen\", "
            "False otherwise. Edit Exam location to change this."
        ),
    )
    # 2026-12-09 — the Settings screen's "Exam location" choice.
    #
    # The iOS app has always kept this in UserDefaults
    # (`Storage.examLocation`), so the server had no idea a user was on
    # the NextGen curriculum. This column is the server-side copy.
    #
    # Values mirror the client's `ExamLocation` enum raw values:
    # "UBE JX", "MPRE", "Florida", "California", "Georgia", "NextGen".
    #
    # It is the SOURCE OF TRUTH for the NextGen cohort: `save()` keeps
    # `is_nextgen` strictly in step with this column, so a student who
    # taps "NextGen" out of curiosity can switch back with no app
    # update. To put a student on the NextGen cohort, set the exam
    # location to "NextGen" -- the flag follows automatically.
    exam_location = CharField(
        max_length=64,
        blank=True,
        default="",
        help_text=(
            "The Settings screen's \"Exam location\". Set it to "
            "\"NextGen\" to put the student on the NextGen cohort."
        ),
    )
    essay_count = IntegerField(default=0)
    mpt_count = IntegerField(default=0)

    # 2026-10-12 — Real-time activity tracker. last_active is set by
    # cbed.middleware.activity_tracker on every authenticated request,
    # debounced to once per 5 minutes per user. last_login_ip and
    # last_login_user_agent are captured on authed requests for IP-based
    # correlation. Indexed because the get_realtime_users command and
    # reconcile_student_geo.py sweep will both query by IP and by recency.
    last_active = DateTimeField(null=True, blank=True, db_index=True)
    last_login_ip = GenericIPAddressField(null=True, blank=True, db_index=True)
    last_login_user_agent = CharField(blank=True, default="", max_length=512)

    def save(self, *args, **kwargs):
        """Keep the NextGen cohort flag strictly in step with the exam
        location.

        `is_nextgen` is DERIVED, not independent: it is True exactly when
        the exam location is "NextGen" (trimmed, case-insensitive), and
        False for every other location -- including a blank one.

        TWO-WAY. Changing the location away from "NextGen" clears the
        flag, so a student who tapped "NextGen" out of curiosity can
        switch back and drop out of the NextGen cohort without an app
        update. This is why the flag is derived rather than
        hand-set: an admin who needs a student on the NextGen cohort
        sets the exam location to "NextGen".

        The location is trimmed on the way in so the "NextGen" match
        cannot be defeated by a stray space.
        """
        self.exam_location = (self.exam_location or "").strip()
        self.is_nextgen = is_nextgen_location(self.exam_location)
        # V261216 -- every user needs a referral code, including the
        # ones created by a data import or a management command that
        # never went through the registration serializer.
        if not self.referral_code:
            self.referral_code = self.generate_referral_code()
        super().save(*args, **kwargs)

    @property
    def is_nextgen_cohort(self):
        """True when this user belongs to the NextGen cohort.

        Derived from the exam location alone -- the same rule `save()`
        applies to the `is_nextgen` column. Reading the location
        directly (rather than the stored flag) means a row edited
        straight in the database, or imported, is still classified
        correctly even before it has been saved once.
        """
        return is_nextgen_location(self.exam_location)
    # The alphabet for a referral code: uppercase letters and digits,
    # minus the characters people read aloud wrongly (0/O, 1/I/L).
    # 8 characters from a 31-character alphabet is ~31**8 = 852
    # billion possibilities, so a collision is not a practical concern
    # -- but the generator still checks, because "not a practical
    # concern" is how collisions happen.
    REFERRAL_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

    @classmethod
    def generate_referral_code(cls):
        """Return an unused 8-character referral code.

        It retries on the (vanishingly rare) collision rather than
        raising, so a signup can never fail because of a code clash.
        """
        import secrets

        for _ in range(50):
            code = "".join(
                secrets.choice(cls.REFERRAL_CODE_ALPHABET) for _ in range(8)
            )
            if not cls.objects.filter(referral_code=code).exists():
                return code
        # 50 collisions in a row means something is very wrong; fall
        # back to a uuid-derived code rather than failing the signup.
        import uuid

        return uuid.uuid4().hex[:8].upper()

    @property
    def has_mentor_badge(self):
        """True once the student has referred at least one person.

        The Mentor badge and the gold aura avatar style are both
        unlocked by this.
        """
        return self.successful_referrals >= 1

    @property
    def member_plan_simple(self):
        if self.member_plan in [
            MemberPlanChoices.BABY_BAR_OCT,
            MemberPlanChoices.BABY_BAR_JUNE,
        ]:
            return MemberPlanSimple.BABY
        elif self.member_plan in [
            MemberPlanChoices.PRO_BAR_JULY,
            MemberPlanChoices.PRO_BAR_FEB,
        ]:
            return MemberPlanSimple.PRO
        return MemberPlanSimple.FREE

    @property
    def points(self):
        return self.results.aggregate(Sum("correct"))["correct__sum"] or 0

    @property
    def last_section(self):
        return self.results.order_by("-created").first()

    @property
    def last_section_name(self):
        return self.current_mbe_section.name

    @points.setter
    def points(self, value):
        pass
