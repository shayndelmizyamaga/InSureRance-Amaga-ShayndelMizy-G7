
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):

    class Role(models.TextChoices):
        USER = "USER", "User"
        ADMIN = "ADMIN", "Administrator"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER
    )

    email = models.EmailField(
        max_length=255,
        unique=True,
        blank=False
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    contact_number = models.CharField(
        max_length=20,
        blank=True
    )

    def __str__(self):
        return self.username


class InsuranceProfile(models.Model):
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name="insurance_profile"
    )
    score = models.PositiveSmallIntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(score__lte=6), name="valid_insurance_profile_score"
            )
        ]

    @property
    def guidance(self):
        if self.score <= 2:
            return (
                "Getting started",
                "List the coverage you already have through family, school, or work. "
                "Start by learning what a premium, a claim, and an exclusion are.",
            )
        if self.score <= 4:
            return (
                "Comparing coverage",
                "Start with the expense that would be hardest to cover. Read sample policies "
                "and compare their limits, exclusions, and costs.",
            )
        return (
            "Reviewing wider responsibilities",
            "List the people or belongings you help protect. Review your existing coverage "
            "and note any questions about gaps or overlapping benefits.",
        )
