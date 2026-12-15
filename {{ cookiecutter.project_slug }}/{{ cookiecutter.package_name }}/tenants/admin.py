from typing import override

from django.contrib import admin
from django_tenants.admin import TenantAdminMixin
lazy from django.db.models import QuerySet
lazy from django.http import HttpRequest

from {{ cookiecutter.package_name }}.accounts.models import User
from {{ cookiecutter.package_name }}.tenants.models import Domain, Tenant


class DomainInline(admin.TabularInline[Domain, Tenant]):
    """An inline admin class for the Domain model."""

    model = Domain
    extra = 0


@admin.register(Tenant)
class TenantAdmin(TenantAdminMixin, admin.ModelAdmin[Tenant]):
    """An admin class for the Tenant model.

    Tenants are managed by superusers from the public schema; off it, the mixin
    limits the admin to the current tenant.
    """

    search_fields = ("name", "slug", "domains__domain")
    list_display = ("name", "slug", "created_at", "updated_at", "_primary_domain")

    inlines = (DomainInline,)

    @override
    def has_module_permission(self, request: HttpRequest) -> bool:
        """Only show the Tenant model to superusers."""
        user = request.user
        return isinstance(user, User) and user.is_active and user.is_superuser

    @override
    def get_queryset(self, request: HttpRequest) -> QuerySet[Tenant]:
        """Get the queryset for the Tenant model."""
        return super().get_queryset(request).prefetch_related("domains")

    @admin.display(description="Primary domain")
    def _primary_domain(self, obj: Tenant) -> str | None:
        """Get the primary domain for a tenant."""
        return next((d.domain for d in obj.domains.all() if d.is_primary), None)
