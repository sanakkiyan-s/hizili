from apps.common.views import AppAPIView


class ReportAPIView(AppAPIView):
    """
    API View for Report Section
    """

    def get(self, request, *args, **kwargs):
        sections = [
            {
                "title": "Products",
                "items": [
                    {
                        "header": "Item-wise Sales",
                        "type": "sale_per_item",
                        "subheader": "Detailed sales data per item",
                        "description": ("Provides a breakdown of sales for each individual item " "in the inventory."),
                    },
                    {
                        "header": "Item Sales by Kitchen",
                        "type": "sale_per_kitchen_item",
                        "subheader": "Sales data categorized by kitchen",
                        "description": (
                            "Shows the sales performance of items based on different " "kitchen locations."
                        ),
                    },
                ],
            },
            {
                "title": "Customers",
                "items": [
                    {
                        "header": "App Logins",
                        "type": "app_logins",
                        "subheader": "Customer login activity analysis",
                        "description": (
                            "Tracks the frequency and patterns of customer logins to "
                            "the app, providing insights into user engagement."
                        ),
                    },
                    {
                        "header": "Customer Order Data",
                        "type": "customer_order",
                        "subheader": "Detailed customer order information",
                        "description": (
                            "Provides comprehensive details about orders placed by "
                            "customers, including order history and preferences."
                        ),
                    },
                    {
                        "header": "Customer Hizli Coins",
                        "type": "hizli_coins",
                        "subheader": "Hizli Coins transaction and balance overview",
                        "description": (
                            "Displays the transaction history and current balance of "
                            "Hizli Coins for customers, helping track loyalty rewards usage."
                        ),
                    },
                ],
            },
            {
                "title": "Kitchens",
                "items": [
                    {
                        "header": "Kitchen Sales Report",
                        "type": "kitchen_earning",
                        "subheader": "Comprehensive kitchen sales analysis",
                        "description": (
                            "Provides detailed insights into the earnings and sales "
                            "performance of kitchens, helping optimize operations."
                        ),
                    }
                ],
            },
        ]

        return self.send_response(data=sections)
