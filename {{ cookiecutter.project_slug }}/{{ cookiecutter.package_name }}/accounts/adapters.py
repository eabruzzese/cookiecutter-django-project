from typing import override

from allauth.account.adapter import DefaultAccountAdapter
from constance import config
lazy from django.http import HttpRequest


class AccountAdapter(DefaultAccountAdapter):
    """A django-allauth adapter for customizing authn flows."""

    @override
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        """Return True if users can open accounts."""
        return config.ACCOUNTS_REGISTRATION_OPEN
