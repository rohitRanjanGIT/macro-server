"""Clerk JWT authentication for Django REST Framework.

Flow:
1. React Native app authenticates with Clerk, gets a session JWT.
2. JWT is sent in Authorization: Bearer <token> header.
3. This class fetches Clerk's JWKS, verifies the token signature + claims.
4. On success, gets or creates a Django User keyed by Clerk's user ID (sub claim).
"""

import jwt
from jwt import PyJWKClient
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

_jwk_client = None


def _get_jwk_client():
    global _jwk_client
    if _jwk_client is None:
        if not settings.CLERK_JWKS_URL:
            raise AuthenticationFailed("CLERK_JWKS_URL is not configured.")
        _jwk_client = PyJWKClient(settings.CLERK_JWKS_URL, cache_keys=True)
    return _jwk_client


class ClerkJWTAuthentication(BaseAuthentication):
    """Verify Clerk-issued JWTs and map to Django User."""

    def authenticate(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            return None

        token = auth_header[7:]
        try:
            signing_key = _get_jwk_client().get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                issuer=settings.CLERK_ISSUER or None,
                options={
                    "verify_aud": False,  # Clerk tokens don't always set aud
                },
            )
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token has expired.")
        except jwt.InvalidTokenError as e:
            raise AuthenticationFailed(f"Invalid token: {e}")

        clerk_user_id = payload.get("sub")
        if not clerk_user_id:
            raise AuthenticationFailed("Token missing 'sub' claim.")

        from accounts.models import User

        user, _ = User.objects.get_or_create(
            clerk_id=clerk_user_id,
            defaults={
                "email": payload.get("email", ""),
                "full_name": payload.get("name", ""),
                "username": clerk_user_id,
            },
        )
        return (user, payload)

    def authenticate_header(self, request):
        return "Bearer"
