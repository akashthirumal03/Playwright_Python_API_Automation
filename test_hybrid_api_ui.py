import allure
from playwright.sync_api import APIRequestContext, Page, expect


@allure.feature("Hybrid API + UI")
@allure.severity(allure.severity_level.CRITICAL)
def test_01_api_to_ui_product_verification(api_context: APIRequestContext, page: Page):
    """Fetches product details via API, then verifies the live web UI matches."""
    # 1. API Step: Fetch the first product directly from the backend API
    api_response = api_context.get("/products/1")
    assert api_response.status == 200
    product = api_response.json()
    expected_title = product["title"]
    expected_price = str(product["price"])

    # 2. UI Step: Open the DummyJSON web page and verify API data renders on screen
    page.goto("https://dummyjson.com")
    expect(page).to_have_title("DummyJSON - Free Fake REST API for Placeholder JSON Data")

    # Open the interactive API tester / docs section or verify live endpoint preview
    page.goto("https://dummyjson.com/products/1")
    page_text = page.locator("body").inner_text()
    assert expected_title in page_text
    assert expected_price in page_text


@allure.feature("Hybrid API + UI")
@allure.severity(allure.severity_level.BLOCKER)
def test_02_api_auth_token_injected_into_browser(api_context: APIRequestContext, page: Page):
    """Logs in via API (fast) and injects the auth token into browser localStorage."""
    # 1. API Step: Authenticate via POST /auth/login instead of filling a slow UI login form
    login_res = api_context.post(
        "/auth/login",
        data={"username": "emilys", "password": "emilyspass"},
    )
    assert login_res.status == 200
    auth_data = login_res.json()
    access_token = auth_data["accessToken"]

    # 2. UI Step: Navigate to domain and inject token directly into browser localStorage
    page.goto("https://dummyjson.com")
    page.evaluate(
        """([token, user]) => {
            localStorage.setItem('accessToken', token);
            localStorage.setItem('username', user);
        }""",
        [access_token, auth_data["username"]],
    )

    # 3. Verify the browser session now holds the authenticated API state
    stored_user = page.evaluate("() => localStorage.getItem('username')")
    stored_token = page.evaluate("() => localStorage.getItem('accessToken')")
    assert stored_user == "emilys"
    assert stored_token == access_token