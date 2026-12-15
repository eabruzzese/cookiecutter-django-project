import pytest
from django.contrib.auth.models import AnonymousUser
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory
lazy from pytest_django import Settings
lazy from pytest_mock import MockerFixture

from .middleware import Enforce2FAMiddleware
from .models import User


def ok(_: HttpRequest) -> HttpResponse:
    return HttpResponse("ok")


def request_as(user: User | AnonymousUser, path: str) -> HttpRequest:
    request = RequestFactory().get(path)
    request.user = user
    return request


class TestEnforce2FAMiddleware:
    @pytest.fixture(autouse=True)
    def require_mfa_for_staff(self, settings: Settings, mocker: MockerFixture) -> None:
        settings.MFA_ENABLED = True
        settings.MFA_REQUIRE_FOR_STAFF = True
        mocker.patch(f"{Enforce2FAMiddleware.__module__}.is_mfa_enabled", return_value=False)

    @pytest.fixture
    def middleware(self) -> Enforce2FAMiddleware:
        return Enforce2FAMiddleware(ok)

    def test_redirects_staff_without_mfa_to_setup(self, middleware: Enforce2FAMiddleware) -> None:
        response = middleware(request_as(User(is_staff=True), "/admin/"))

        assert response.status_code == 302
        assert response["Location"] == "/accounts/2fa/totp/activate/"

    @pytest.mark.parametrize(
        "path",
        [
            "/accounts/2fa/totp/activate/",
            "/accounts/2fa/",
            "/accounts/reauthenticate/",
            "/accounts/reauthenticate/code/",
            "/accounts/reauthenticate/code/confirm/",
            "/accounts/logout/",
        ],
    )
    def test_allows_account_and_mfa_flows(
        self, middleware: Enforce2FAMiddleware, path: str
    ) -> None:
        response = middleware(request_as(User(is_staff=True), path))

        assert response.status_code == 200

    def test_ignores_non_staff(self, middleware: Enforce2FAMiddleware) -> None:
        response = middleware(request_as(User(), "/admin/"))

        assert response.status_code == 200

    def test_ignores_anonymous_users(self, middleware: Enforce2FAMiddleware) -> None:
        response = middleware(request_as(AnonymousUser(), "/admin/"))

        assert response.status_code == 200
