from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Only allow users to access their own objects (obj.user == request.user)."""

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsOwnerOrReadOnly(BasePermission):
    """Owner can edit; others can only read.

    Used for food items where system foods are readable by all
    but user-created foods are only editable by the creator.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return getattr(obj, "created_by", None) == request.user
