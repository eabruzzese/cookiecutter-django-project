import pytest
from django.contrib import admin
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory

from {{ cookiecutter.package_name }}.accounts.models import User

from .admin import TenantAdmin
from .models import Tenant


@pytest.mark.parametrize(
    ("user", "expected"),
    [
        (User(is_staff=True, is_superuser=True), True),
        (User(is_staff=True, is_superuser=True, is_active=False), False),
        (User(is_staff=True), False),
        (AnonymousUser(), False),
    ],
)
def test_tenant_admin_is_only_shown_to_superusers(
    user: User | AnonymousUser, *, expected: bool
) -> None:
    request = RequestFactory().get("/admin/")
    request.user = user

    assert TenantAdmin(Tenant, admin.site).has_module_permission(request) is expected
