import pytest
from typing import Generator
from playwright.sync_api import Playwright, APIRequestContext

BASE_URL = "https://dummyjson.com"


@pytest.fixture(scope="session")
def api_context(playwright: Playwright) -> Generator[APIRequestContext, None, None]:
    """Creates a reusable HTTP client pointing to DummyJSON."""
    context = playwright.request.new_context(
        base_url=BASE_URL,
        extra_http_headers={"Content-Type": "application/json"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def auth_headers(api_context: APIRequestContext) -> dict:
    """Logs in once per test session and returns Bearer token headers."""
    response = api_context.post(
        "/auth/login",
        data={"username": "emilys", "password": "emilyspass"},
    )
    assert response.status == 200, f"Setup login failed: {response.text()}"
    token = response.json()["accessToken"]
    return {"Authorization": f"Bearer {token}"}