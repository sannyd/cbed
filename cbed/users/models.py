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
    is_nextgen = BooleanField(default=False)
    # 2026-12-09 — the Settings screen's "Exam location" choice.
    #
    # The iOS app has always kept this in UserDefaults
    # (`Storage.examLocation`), so the server had no idea a user was on
    # the NextGen curriculum. This column is the server-side copy.
    #
    # Values mirror the client's `ExamLocation` enum raw values:
    # "UBE JX", "MPRE", "Florida", "California", "Georgia", "NextGen".
    #
    # It exists so the NextGen cohort can be DETECTED rather than only
    # hand-flagged: `save()` auto-syncs `is_nextgen = True` whenever the
    # location is "NextGen", and the Scoreboard treats a user as NextGen
    # when EITHER this column says "NextGen" OR `is_nextgen` is already
    # True.
    exam_location = CharField(max_length=64, blank=True, default="")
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
        """Auto-sync the NextGen cohort flag from the exam location.

        When the exam location is "NextGen" the user is on the NextGen
        curriculum, so `is_nextgen` is set to True automatically. That
        keeps the flag in step with the setting the student actually
        chose, instead of requiring an admin action for every student.

        ONE DIRECTION ONLY. The flag is never CLEARED by this method:
        an admin may flag a user as NextGen for reasons the client does
        not know about (a migrated cohort, a manual correction), and a
        later client push of a different exam location must not silently
        undo that. Clearing is an explicit admin action.

        The location is trimmed on the way in so the "NextGen" match
        cannot be defeated by a stray space.
        """
        self.exam_location = (self.exam_location or "").strip()
        if self.exam_location.lower() == "NextGen".lower():
            self.is_nextgen = True
        super().save(*args, **kwargs)

    @property
    def is_nextgen_cohort(self):
        """True when this user belongs to the NextGen cohort.

        A user is NextGen when EITHER the admin flag `is_nextgen` is
        True OR the exam location is "NextGen" (case-insensitive). The
        flag is normally synced by `save()`, but the location is checked
        independently so a row edited directly in the database (or
        imported) is still classified correctly.
        """
        if self.is_nextgen:
            return True
        return (self.exam_location or "").strip().lower() == "nextgen"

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
