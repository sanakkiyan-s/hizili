from django.http import HttpResponse, JsonResponse
from django.views import View
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.views import SpectacularAPIView


class MobileSchemaGenerator(SchemaGenerator):
    """
    Generates schema only for APIs tagged as 'Mobile' or 'Customer'.
    """

    ALLOWED_TAGS = [
        "Address",
        "Brew Mark",
        "Category",
        "Product",
        "Home Page",
        "Cart",
        "Order",
        "Ratings",
        "Coupon",
        "User",
        "Ticket",
        "Coin",
        "Referral",
    ]  # Add more tags if needed

    def get_schema(self, request=None, public=False):
        schema = super().get_schema(request, public)
        filtered_paths = {}

        for path, path_schema in schema["paths"].items():
            # Check if ANY operation has at least one allowed tag
            if any(
                any(tag in self.ALLOWED_TAGS for tag in operation.get("tags", []))
                for operation in path_schema.values()
            ):
                filtered_paths[path] = path_schema

        schema["paths"] = filtered_paths
        return schema


class MobileSchemaView(SpectacularAPIView):
    generator_class = MobileSchemaGenerator


class CachedMobileSchemaView(View):
    """
    Serves the pre-generated schema.yaml file instead of dynamically generating it.
    """

    def get(self, request, *args, **kwargs):
        try:
            with open("./schema.yaml") as file:
                schema_data = file.read()
            return HttpResponse(schema_data, content_type="application/x-yaml")
        except FileNotFoundError:
            return JsonResponse({"error": "Schema file not found"}, status=500)
