from apps.access.config import UserTypeChoices
from apps.access.models import User, UserProfilePicture
from apps.access.serializers import BaseUserDetailSerializer, BaseUserSerializer, UserProfileUpdateSerializer
from apps.common.views import AppAPIView, AppModelListAPIViewSet, get_upload_api_view


class UserProfileAPIView(AppAPIView):
    """
    API View Set for User Profile Details.

    This view handles retrieving user profile information for the authenticated user.

    Methods:
        - GET: Retrieves the user's profile details using the specified serializer.

    Attributes:
        serializer_class (BaseUserDetailSerializer): The serializer class used for user profile data.
    """

    serializer_class = BaseUserDetailSerializer

    def get(self, request):
        """
        Retrieves the user profile details for the authenticated user.

        The user is fetched using the `get_user` method, and the profile data
        is serialized using the specified serializer class.

        Returns:
            Response: A JSON response containing the serialized user profile data.
        """

        user = self.get_user()
        serializer = self.serializer_class(user)
        return self.send_response(serializer.data)


class UserProfileUpdateAPIView(AppAPIView):
    """
    API View for updating user profile information.

    This view allows authenticated users to update their profile details.

    Methods:
        - PUT: Updates the user's profile information using the specified serializer.

    Attributes:
        serializer_class (UserProfileUpdateSerializer): The serializer class used for updating user profile data.
    """

    serializer_class = UserProfileUpdateSerializer

    def put(self, request):
        """
        Updates the user profile information for the authenticated user.

        The user is fetched using the `get_user` method. The profile data is validated
        using the specified serializer, and the changes are saved.

        Returns:
            Response: A JSON response containing the updated user profile data.
        """

        user = self.get_user()
        serializer = self.get_valid_serializer(instance=user)
        serializer.save()
        return self.send_response(serializer.data)


class UserListAPIViewSet(AppModelListAPIViewSet):
    """
    API View Set for listing all users.

    This view provides a list of all users, excluding those with the user type 'admin'.
    It supports filtering by user type and searching by phone number and name.

    Attributes:
        queryset (QuerySet): A queryset of users excluding admin users.
        serializer_class (BaseUserSerializer): The serializer class used for user data.
        filterset_fields (list): Fields that can be used for filtering the user list.
        search_fields (list): Fields that can be used for searching in the user list.
    """

    queryset = User.objects.exclude(user_type=UserTypeChoices.admin)
    serializer_class = BaseUserSerializer
    filterset_fields = ["user_type"]
    search_fields = ["phone_number", "name"]


ProfilePictureUploadAPIView = get_upload_api_view(meta_model=UserProfilePicture)
