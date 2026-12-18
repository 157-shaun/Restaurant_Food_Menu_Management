
from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import UserProfile


class RegisterSerializer(serializers.ModelSerializer):

    confirm_password = serializers.CharField(
        write_only=True,
        required=True
    )

    email = serializers.EmailField(
        required=True,
        error_messages={
            "invalid": "Invalid email format."
        }
    )

    phone = serializers.RegexField(
        regex=r'^[0-9]{10}$',
        max_length=10,
        write_only=True,
        error_messages={
            'invalid': 'Phone number must contain exactly 10 digits.'
        }
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "confirm_password",
            "phone"
        ]

        extra_kwargs = {
            "password": {"write_only": True}
        }

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return data

    # Check existing username
    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "Username already exists. Please choose another username."
            )

        return value

    # Validate email format and check existing email
    def validate_email(self, value):
        email = value.strip()

        if any(char.isupper() for char in email):
            raise serializers.ValidationError(
                "Invalid email format."
            )

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "Email already exists. Please use another email."
            )

        return email

    # Validate password conditions
    def validate_password(self, value):

        if len(value) < 8:
            raise serializers.ValidationError(
                "Password must contain at least 8 characters."
            )

        if not any(char.isupper() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not any(char.islower() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not any(char.isdigit() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one number."
            )

        if not any(not char.isalnum() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one special character."
            )

        return value

    # Create user and profile
    def create(self, validated_data):

        validated_data.pop("confirm_password")
        phone = validated_data.pop("phone")

        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"]
        )

        UserProfile.objects.create(
            user=user,
            phone=phone
        )

        return user


class LoginSerializer(serializers.Serializer):

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):

        username = data.get("username")
        password = data.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            raise serializers.ValidationError(
                "Invalid username or password."
            )

        data["user"] = user

        return data
