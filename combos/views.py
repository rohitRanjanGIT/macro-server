from rest_framework import viewsets

from core.mixins import AutoUserMixin, UserFilterMixin
from .models import Combo
from .serializers import ComboCreateSerializer, ComboListSerializer, ComboSerializer


class ComboViewSet(UserFilterMixin, AutoUserMixin, viewsets.ModelViewSet):
    queryset = Combo.objects.all()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return ComboCreateSerializer
        if self.action == "list":
            return ComboListSerializer
        return ComboSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get("search")
        tags = self.request.query_params.get("tags")
        if search:
            qs = qs.filter(name__icontains=search)
        if tags:
            for tag in tags.split(","):
                qs = qs.filter(tags__contains=[tag.strip()])
        return qs
