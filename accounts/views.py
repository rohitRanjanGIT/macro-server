from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserProfile
from .serializers import UserProfileSerializer, UserSerializer, UserUpdateSerializer


class UserMeView(generics.RetrieveUpdateAPIView):
    """GET /users/me/ — current user info, PATCH to update settings."""

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return UserUpdateSerializer
        return UserSerializer


class UserProfileView(APIView):
    """GET/PUT /users/me/profile/ — onboarding profile with computed nutrition."""

    def get(self, request):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {"detail": "Profile not found. Complete onboarding first."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(UserProfileSerializer(profile).data)

    def put(self, request):
        profile, created = UserProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "goal": "track",
                "sex": "other",
                "age": 25,
                "height_cm": 170,
                "weight_kg": 70,
                "activity_level": "moderate",
            },
        )
        serializer = UserProfileSerializer(profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_200_OK if not created else status.HTTP_201_CREATED,
        )


class CompleteOnboardingView(APIView):
    """POST /users/me/onboarding/complete/ — marks user as onboarded."""

    def post(self, request):
        request.user.is_onboarded = True
        request.user.save(update_fields=["is_onboarded"])
        return Response({"is_onboarded": True})


class DeleteAccountView(APIView):
    """DELETE /auth/account/delete/ — permanently delete account + cascade."""

    def delete(self, request):
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
