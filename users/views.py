from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from .models import RegisteredUser
from .serializers import RegisteredUserSerializer


class RegisteredUserViewSet(viewsets.ModelViewSet):
    queryset = RegisteredUser.objects.all()
    serializer_class = RegisteredUserSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filterset_fields = ["status"]
    search_fields = ["full_name", "email"]

    @action(detail=True, methods=["patch"], url_path="toggle-status")
    def toggle_status(self, request, pk=None):
        user = self.get_object()
        user.status = "Inactive" if user.status == "Active" else "Active"
        user.save(update_fields=["status", "updated_at"])
        serializer = self.get_serializer(user)
        return Response(
            {
                "message": f"User status changed to {user.status}.",
                "user": serializer.data,
            },
            status=status.HTTP_200_OK,
        )