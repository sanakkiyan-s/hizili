from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.common.views import AllowAdminOnly, AppAPIView
from apps.notification.tasks import send_push_notification


class SendNotificationView(AppAPIView):
    """
    A view for sending notifications to users based on their type or group.
    """

    permission_classes = [AllowAdminOnly]
    feature = "Notifications"

    def post(self, request):
        users = request.data.get("users", [])
        title = request.data.get("title", "Default Title")
        body = request.data.get("body", "Default Body")
        data = request.data.get("data", {})

        if users == "all":
            user_ids = self.get_all_users()
        elif users == "lead":
            user_ids = self.get_lead_users()
        elif users == "customer":
            user_ids = self.get_customer_users()
        elif isinstance(users, list):
            user_ids = users
        if not users:
            return self.send_response({"error": "Invalid users"}, status=400)
        if not title or not body:
            return self.send_error_response({"error": "Title and body content is required"})

        # Send notification
        send_push_notification.delay(list(user_ids), title, body, data)
        return self.send_response({"message": "Notification sent Successfully"})

    def get_all_users(self):
        return [user.id for user in User.objects.filter(user_type=UserTypeChoices.customer)]

    def get_lead_users(self):
        return [user.id for user in User.objects.filter(user_type=UserTypeChoices.customer, is_lead=True)]

    def get_customer_users(self):
        return [user.id for user in User.objects.filter(user_type=UserTypeChoices.customer, is_lead=False)]
