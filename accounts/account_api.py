
from rest_framework.views import APIView
from django.contrib.auth.models import User
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated 
from django.shortcuts import get_object_or_404

from .serializers import RegisterSerializer, LoginSerializer


class RegisterAPI(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message": "Registration successful!",
                    "user": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class LoginAPI(APIView):

    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data["user"]

            refresh = RefreshToken.for_user(user)

            # Create profile if it doesn't exist
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={"phone": ""}
            )

            return Response({
                "message": "Login successful!",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "phone": profile.phone,
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser
                },
                "refresh": str(refresh),
                "access": str(refresh.access_token)
            }, status=status.HTTP_200_OK)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class ProfileAPI(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={"phone": ""}
        )

        return Response({
            "username": user.username,
            "email": user.email,
            "phone": profile.phone
        }, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user

        email = request.data.get("email", "").strip()
        phone = request.data.get("phone", "")

        # Validate email
        email_serializer = serializers.EmailField()

        try:
            email = email_serializer.run_validation(email)
        except serializers.ValidationError as error:
            return Response(
                {"email": error.detail},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check duplicate email
        if User.objects.filter(
            email__iexact=email
        ).exclude(id=user.id).exists():

            return Response(
                {"email": "This email is already registered."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate phone
        if not isinstance(phone, str) or not phone.isdigit() or len(phone) != 10:
            return Response(
                {"phone": "Phone number must contain exactly 10 digits."},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={"phone": ""}
        )

        user.email = email
        user.save(update_fields=["email"])

        profile.phone = phone
        profile.save(update_fields=["phone"])

        return Response({
            "message": "Profile updated successfully!",
            "username": user.username,
            "email": user.email,
            "phone": profile.phone
        }, status=status.HTTP_200_OK)
        
class DeleteAccountAPI(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user

        user.delete()

        return Response(
            {"message": "Account deleted successfully!"},
            status=status.HTTP_200_OK
        )



# Admin: View all registered users
class AdminUsersAPI(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        if not request.user.is_superuser:
            return Response(
                {"error": "Only admins can access registered users."},
                status=status.HTTP_403_FORBIDDEN
            )

        users = User.objects.filter(
            is_superuser=False
        ).order_by("id")

        user_list = []

        for user in users:
            profile = UserProfile.objects.filter(user=user).first()

            user_list.append({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "phone": profile.phone if profile else ""
            })

        return Response(user_list, status=status.HTTP_200_OK)


# Admin: Delete a registered user
class AdminDeleteUserAPI(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, user_id):

        if not request.user.is_superuser:
            return Response(
                {"error": "Only admins can delete users."},
                status=status.HTTP_403_FORBIDDEN
            )

        user = get_object_or_404(
            User,
            id=user_id,
            is_superuser=False
        )

        username = user.username
        user.delete()

        return Response({
            "message": f"User {username} deleted successfully!"
        }, status=status.HTTP_200_OK)
