class UserFilterMixin:
    """Auto-filter queryset to only include the authenticated user's objects."""

    user_field = "user"

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(**{self.user_field: self.request.user})


class AutoUserMixin:
    """Auto-set the user field to request.user on create."""

    user_field = "user"

    def perform_create(self, serializer):
        serializer.save(**{self.user_field: self.request.user})
