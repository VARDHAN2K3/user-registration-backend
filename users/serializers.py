import json
import re
from datetime import date
from rest_framework import serializers
from .models import RegisteredUser


class RegisteredUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=6)
    confirm_password = serializers.CharField(write_only=True, required=False)
    hobbies = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )

    class Meta:
        model = RegisteredUser
        fields = [
            "id",
            "full_name",
            "email",
            "password",
            "confirm_password",
            "mobile_number",
            "age",
            "date_of_birth",
            "gender",
            "country",
            "state",
            "hobbies",
            "profile_picture",
            "address",
            "terms_accepted",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def to_internal_value(self, data):
        # Handle multipart/form-data where hobbies is sent as a JSON string
        mutable_data = data.copy() if hasattr(data, "copy") else dict(data)
        raw_hobbies = mutable_data.get("hobbies")
        if isinstance(raw_hobbies, str):
            try:
                parsed = json.loads(raw_hobbies)
                if hasattr(mutable_data, "setlist"):
                    mutable_data.setlist("hobbies", parsed)
                else:
                    mutable_data["hobbies"] = parsed
            except json.JSONDecodeError:
                pass
        return super().to_internal_value(mutable_data)

    def validate_full_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Full name must be at least 2 characters.")
        return value.strip()

    def validate_email(self, value):
        qs = RegisteredUser.objects.filter(email__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This email address is already registered.")
        return value.lower()

    def validate_mobile_number(self, value):
        if not re.match(r"^\+?[0-9]{10,15}$", value):
            raise serializers.ValidationError(
                "Enter a valid 10 to 15 digit mobile number."
            )
        return value

    def validate_age(self, value):
        if value < 18 or value > 120:
            raise serializers.ValidationError("Age must be between 18 and 120.")
        return value

    def validate_date_of_birth(self, value):
        if value >= date.today():
            raise serializers.ValidationError("Date of birth must be in the past.")
        return value

    def validate_profile_picture(self, value):
        if not value:
            return value
        allowed_types = ["image/jpeg", "image/png", "image/webp"]
        if hasattr(value, "content_type") and value.content_type not in allowed_types:
            raise serializers.ValidationError(
                "Only JPEG, PNG, and WEBP images are allowed."
            )
        max_size = 2 * 1024 * 1024  # 2MB
        if value.size > max_size:
            raise serializers.ValidationError("Profile picture must be under 2MB.")
        return value

    def validate_terms_accepted(self, value):
        if not value:
            raise serializers.ValidationError(
                "You must accept the Terms and Conditions."
            )
        return value

    def validate(self, attrs):
        is_create = self.instance is None
        password = attrs.get("password")
        confirm_password = attrs.pop("confirm_password", None)

        if is_create:
            if not password:
                raise serializers.ValidationError({"password": "Password is required."})
            if password != confirm_password:
                raise serializers.ValidationError(
                    {"confirm_password": "Passwords do not match."}
                )
        elif password or confirm_password:
            if password != confirm_password:
                raise serializers.ValidationError(
                    {"confirm_password": "Passwords do not match."}
                )

        dob = attrs.get("date_of_birth", getattr(self.instance, "date_of_birth", None))
        age = attrs.get("age", getattr(self.instance, "age", None))
        if dob and age:
            today = date.today()
            calc_age = (
                today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            )
            if abs(calc_age - age) > 1:
                raise serializers.ValidationError(
                    {"age": f"Age ({age}) does not match Date of Birth ({calc_age} yrs)."}
                )
        return attrs

    def create(self, validated_data):
        raw_password = validated_data.pop("password")
        user = RegisteredUser(**validated_data)
        user.set_hashed_password(raw_password)
        user.save()
        return user

    def update(self, instance, validated_data):
        raw_password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if raw_password:
            instance.set_hashed_password(raw_password)
        instance.save()
        return instance