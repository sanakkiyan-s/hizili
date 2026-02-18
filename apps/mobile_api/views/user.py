from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.common.views import AppAPIView
from apps.mobile_api.serializers import AppUserDetailSerializer


@extend_schema_view(
    list=extend_schema(exclude=False),
    retrieve=extend_schema(exclude=True),
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)
@extend_schema(tags=["User"])
class AppUserProfileAPIView(AppAPIView):
    """API ViewSet For User Details in Mobile App"""

    serializer_class = AppUserDetailSerializer

    def get(self, request):
        """Get function for view user profiles"""

        user = self.get_user()
        serializer = self.serializer_class(user)
        return self.send_response(serializer.data)
