import math

from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import serializers

from apps.access.config import UserTypeChoices
from apps.access.models import User
from apps.common.helpers import calculate_percentage
from apps.customer.config import CartItemTypeChoice
from apps.order.config import OrderStatusChoices
from apps.order.models import Order, OrderItem


class DashBoardSerializer(serializers.Serializer):
    """Serializer class for Main Dashboard in Admin Website"""

    today_sales = serializers.SerializerMethodField()
    total_sales = serializers.SerializerMethodField()
    total_orders = serializers.SerializerMethodField()
    total_customers = serializers.SerializerMethodField()

    def get_today_sales(self, obj):
        """
        Calculate today's sales and the  difference compared to yesterday's sales.
        """

        today = timezone.localtime(timezone.now()).date()
        yesterday = today - timezone.timedelta(days=1)
        user = self.context.get("user")
        if user.user_type == UserTypeChoices.kitchen:
            sales_data = (
                Order.objects.filter(
                    kitchen__kitchen_user=user,
                    created_at__date__in=[yesterday, today],
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__date")
                .annotate(total_sales=Sum("payable_amount"))
            )
        else:
            sales_data = (
                Order.objects.filter(
                    created_at__date__in=[yesterday, today], order_status=OrderStatusChoices.delivered
                )
                .values("created_at__date")
                .annotate(total_sales=Sum("payable_amount"))
            )

        sales_dict = {item["created_at__date"]: item["total_sales"] or 0 for item in sales_data}
        today_sale = math.floor(sales_dict.get(today, 0))
        yesterday_sale = math.floor(sales_dict.get(yesterday, 0))

        today_sale_differ = calculate_percentage(today_sale, yesterday_sale)

        return {
            "title": "TODAY’S SALE",
            "description": "Today's sales and comparison with yesterday's sales.",
            "today_sale": today_sale,
            "yesterday_sale": yesterday_sale,
            "today_sale_differ": today_sale_differ,
        }

    def get_total_sales(self, obj):
        """
        Calculate the total sales for the current month and the  difference
        compared to the previous month.
        """

        today = timezone.localtime(timezone.now())
        previous_month = today - timezone.timedelta(days=today.day)
        current_month_start = today.replace(day=1)
        user = self.context.get("user")

        if user.user_type == UserTypeChoices.kitchen:
            sales_data = (
                Order.objects.filter(
                    kitchen__kitchen_user=user,
                    created_at__date__gte=previous_month.replace(day=1),
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__month")
                .annotate(total_sales=Sum("payable_amount"))
            )
        else:
            sales_data = (
                Order.objects.filter(
                    created_at__date__gte=previous_month.replace(day=1), order_status=OrderStatusChoices.delivered
                )
                .values("created_at__month")
                .annotate(total_sales=Sum("payable_amount"))
            )

        sales_dict = {item["created_at__month"]: item["total_sales"] or 0 for item in sales_data}
        previous_month_total_sales = math.floor(sales_dict.get(previous_month.month, 0))
        current_month_total_sales = math.floor(sales_dict.get(current_month_start.month, 0))

        total_sale_differ = calculate_percentage(current_month_total_sales, previous_month_total_sales)

        return {
            "title": "TOTAL SALES",
            "description": "Total sales for the current month and comparison with the previous month.",
            "total_sale": current_month_total_sales,
            "previous_month_sales": previous_month_total_sales,
            "total_sale_differ": total_sale_differ,
        }

    def get_total_orders(self, obj):
        """
        Calculate the total orders for the current month and the  difference
        compared to the previous month.
        """

        today = timezone.localtime(timezone.now())
        previous_month = today - timezone.timedelta(days=today.day)
        current_month_start = today.replace(day=1)
        user = self.context.get("user")

        if user.user_type == UserTypeChoices.kitchen:
            orders_data = (
                Order.objects.filter(
                    kitchen__kitchen_user=user,
                    created_at__date__gte=previous_month.replace(day=1),
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__month")
                .annotate(total_orders=Count("id"))
            )
        else:
            orders_data = (
                Order.objects.filter(
                    created_at__date__gte=previous_month.replace(day=1), order_status=OrderStatusChoices.delivered
                )
                .values("created_at__month")
                .annotate(total_orders=Count("id"))
            )

        orders_dict = {item["created_at__month"]: item["total_orders"] or 0 for item in orders_data}
        previous_month_total_orders = orders_dict.get(previous_month.month, 0)
        current_month_total_orders = orders_dict.get(current_month_start.month, 0)

        total_orders_differ = calculate_percentage(current_month_total_orders, previous_month_total_orders)

        return {
            "title": "TOTAL ORDERS",
            "description": "Total orders for the current month and comparison with the previous month.",
            "total_orders": current_month_total_orders,
            "previous_month_total_orders": previous_month_total_orders,
            "total_orders_differ": total_orders_differ,
        }

    def get_total_customers(self, obj):
        """
        Calculate the total number of customers for the current month and the
        difference compared to the previous month.
        """

        today = timezone.localtime(timezone.now())
        yesterday = today - timezone.timedelta(days=1)
        current_month = today.month
        previous_month = (today - timezone.timedelta(days=today.day)).month
        user = self.context.get("user")

        if user.user_type == UserTypeChoices.kitchen:
            today = today.date()
            order_data = (
                Order.objects.filter(
                    kitchen__kitchen_user=user,
                    created_at__date__in=[yesterday, today],
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__date")
                .annotate(total_orders=Count("id"))
            )
            order_dict = {item["created_at__date"]: item["total_orders"] or 0 for item in order_data}
            today_order = math.floor(order_dict.get(today, 0))
            yesterday_order = math.floor(order_dict.get(yesterday, 0))
            today_order_differ = calculate_percentage(today_order, yesterday_order)
            return {
                "title": "TODAY’S  ORDERS",
                "description": "Today's Order and comparison with yesterday's Order.",
                "today_order": today_order,
                "yesterday_order": yesterday_order,
                "order_differ": today_order_differ,
            }

        else:
            customer_data = (
                User.objects.filter(
                    l2c_converted_on__month__in=[previous_month, current_month], user_type=UserTypeChoices.customer
                )
                .values("l2c_converted_on__month")
                .annotate(total_customers=Count("id"))
            )

            customer_dict = {item["l2c_converted_on__month"]: item["total_customers"] or 0 for item in customer_data}
            previous_month_data = customer_dict.get(previous_month, 0)
            current_month_data = customer_dict.get(current_month, 0)

            customer_differ = calculate_percentage(current_month_data, previous_month_data)
            return {
                "title": "TOTAL CUSTOMERS",
                "description": "Total customers for the current month and comparison with the previous month.",
                "total_customers": current_month_data,
                "previous_month_customers": previous_month_data,
                "customer_differ": customer_differ,
            }


class TopSellingProductSerializer(serializers.Serializer):
    """
    Retrieves the top 4 selling products for the current month.
    """

    top_selling_products = serializers.SerializerMethodField()

    def get_top_selling_products(self, obj):
        """
        Retrieves the top 4 selling products for the current month.
        """

        period = self.context.get("period")
        user = self.context.get("user")

        today = timezone.localtime(timezone.now())

        period_dict = {
            "last_7_days": today - timezone.timedelta(days=7),
            "previous_month": today.replace(day=1, month=(today.month - 1) if today.month != 1 else 12),
            "current_month": today.replace(day=1),
        }

        if period not in period_dict:
            start_date = period_dict.get("last_7_days").date()
        else:
            start_date = period_dict[period].date()

        if user.user_type == UserTypeChoices.kitchen:
            top_products = (
                OrderItem.objects.filter(
                    order__kitchen__kitchen_user=user,
                    created_at__date__gte=start_date,
                    order__order_status=OrderStatusChoices.delivered,
                )
                .values("product__identity", "combo__identity", "type")
                .annotate(total_quantity=Sum("quantity"))
                .order_by("-total_quantity")[:4]
            )
        elif user.user_type == UserTypeChoices.admin:
            top_products = (
                OrderItem.objects.filter(
                    order__created_at__date__gte=start_date, order__order_status=OrderStatusChoices.delivered
                )
                .values("product__identity", "combo__identity", "type")
                .annotate(total_quantity=Sum("quantity"))
                .order_by("-total_quantity")[:4]
            )
        else:
            raise serializers.ValidationError("You dont have Permission to Access this API")

        return [
            {
                "product_name": item["product__identity"]
                if item["type"] == CartItemTypeChoice.product
                else item["combo__identity"],
                "total_quantity": item["total_quantity"],
            }
            for item in top_products
        ]


class SalesReportSerializer(serializers.Serializer):
    """"""

    sales_report = serializers.SerializerMethodField()

    def get_sales_report(self, obj):
        period = self.context.get("period", "twelve_months")
        user = self.context.get("user")
        today = timezone.localtime(timezone.now())

        period_lengths = {
            "three_months": 3,
            "six_months": 6,
            "nine_months": 9,
            "twelve_months": 12,
        }
        months_back = period_lengths.get(period, 12)

        start_date = today.replace(day=1)
        for _ in range(months_back - 1):
            start_date = (start_date - timezone.timedelta(days=1)).replace(day=1)

        if user.user_type == UserTypeChoices.kitchen:
            sales_data = (
                Order.objects.filter(
                    kitchen__kitchen_user=user,
                    created_at__gte=start_date,
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__year", "created_at__month")
                .annotate(total_sales=Sum("payable_amount"))
            )
        elif user.user_type == UserTypeChoices.admin:
            sales_data = (
                Order.objects.filter(
                    created_at__gte=start_date,
                    order_status=OrderStatusChoices.delivered,
                )
                .values("created_at__year", "created_at__month")
                .annotate(total_sales=Sum("payable_amount"))
            )
        else:
            raise serializers.ValidationError("You dont have Permission to Access this API")

        sales_lookup = {
            (item["created_at__year"], item["created_at__month"]): math.floor(item["total_sales"] or 0)
            for item in sales_data
        }

        month_names = {
            1: "Jan",
            2: "Feb",
            3: "Mar",
            4: "Apr",
            5: "May",
            6: "Jun",
            7: "Jul",
            8: "Aug",
            9: "Sep",
            10: "Oct",
            11: "Nov",
            12: "Dec",
        }

        results = []
        current = start_date
        for _ in range(months_back):
            year = current.year
            month = current.month
            sales = sales_lookup.get((year, month), 0)

            results.append({"month": month_names[month], "year": year, "sales": sales})

            if month == 12:
                current = timezone.datetime(year + 1, 1, 1, tzinfo=timezone.get_default_timezone())
            else:
                current = timezone.datetime(year, month + 1, 1, tzinfo=timezone.get_default_timezone())

        return results
