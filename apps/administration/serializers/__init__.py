# flake8: noqa
from .export import ExportListSerializer
from .upload import UploadListSerializer
from .ticket import TicketCUDSerializer, TicketListSerializer, TicketDetailSerializer, TicketDashboardSerializer
from .systemlog import SystemLogListSerializer
from .dashboard import DashBoardSerializer, TopSellingProductSerializer, SalesReportSerializer
from .note import NoteCUDserializer, NoteDetailSerializer
from .user_roles import (
    UserRolesListSerializer,
    UserRoleCUDSerializer,
    PermissionListSerializer,
    RolesListSerializer,
    AdminUserCUDSerializer,
)
from .banners import BannerListSerializer, BannerUpdateSerializer, BannerDetailSerializer
