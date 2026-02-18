# flake8: noqa
from .ledger import urlpatterns as ledger_urlpatterns
from .referral import urlpatterns as referral_urlpatterns

urlpatterns = ledger_urlpatterns + referral_urlpatterns
