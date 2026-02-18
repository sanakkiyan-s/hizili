from django.core.management.base import BaseCommand

from apps.access.models import Feature, UserRole


class Command(BaseCommand):
    help = "Initializes the app by running the necessary initial commands."

    def handle(self, *args, **kwargs):
        """Call all the necessary commands."""

        features = [
            "Orders",
            "Inventory",
            "Customers",
            "Kitchens",
            "Tickets",
            "Finance",
            "Reports",
            "Coupons",
            "Roles & Permissions",
            "System Logs",
            "Notifications",
        ]

        user_roles = ["Super Admin"]

        for feature in features:
            try:
                Feature(identity=feature).save()

            except Exception as e:
                # Log or handle other exceptions as necessary
                print(f"An error occurred: {e}")

        for user_role in user_roles:
            permission_flag = user_role == "Super Admin"

            user_role = UserRole(identity=user_role)
            user_role.save()
            user_role.create_default_permissions(permission_flag)
