from rest_framework import viewsets

from core.mixins import AutoUserMixin, UserFilterMixin
from .models import Recipe
from .serializers import RecipeCreateSerializer, RecipeListSerializer, RecipeSerializer


class RecipeViewSet(UserFilterMixin, AutoUserMixin, viewsets.ModelViewSet):
    queryset = Recipe.objects.all()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return RecipeCreateSerializer
        if self.action == "list":
            return RecipeListSerializer
        return RecipeSerializer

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
