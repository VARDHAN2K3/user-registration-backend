from django.db import models
from django.contrib.auth.hashers import make_password


class RegisteredUser(models.Model):
    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]
    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Inactive", "Inactive"),
    ]

    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    mobile_number = models.CharField(max_length=15)
    age = models.PositiveIntegerField()
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    hobbies = models.JSONField(default=list, blank=True)
    profile_picture = models.ImageField(upload_to="profiles/", null=True, blank=True)
    address = models.TextField()
    terms_accepted = models.BooleanField(default=False)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="Active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def set_hashed_password(self, raw_password):
        self.password = make_password(raw_password)

    def __str__(self):
        return f"{self.full_name} ({self.email})"