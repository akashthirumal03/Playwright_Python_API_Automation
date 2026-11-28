import json
import allure
import pytest
from jsonschema import validate
from playwright.sync_api import APIRequestContext
from schemas import CREATED_PRODUCT_SCHEMA, USER_PROFILE_SCHEMA


# 1. User Login (POST)
@allure.feature("Authentication")
@allure.severity(allure.severity_level.BLOCKER)
def test_01_user_login(api_context: APIRequestContext):
    response = api_context.post(
        "/auth/login",
        data={"username": "emilys", "password": "emilyspass"},
    )
    assert response.status == 200
    body = response.json()
    allure.attach(json.dumps(body, indent=2), name="Login Response", attachment_type=allure.attachment_type.JSON)
    assert "accessToken" in body and len(body["accessToken"]) > 0


# 2. Get Current Authenticated User + JSON Schema Validation (GET)
@allure.feature("Authentication")
@allure.severity(allure.severity_level.CRITICAL)
def test_02_get_current_user(api_context: APIRequestContext, auth_headers: dict):
    response = api_context.get("/auth/me", headers=auth_headers)
    assert response.status == 200
    body = response.json()
    allure.attach(json.dumps(body, indent=2), name="User Profile Response", attachment_type=allure.attachment_type.JSON)
    validate(instance=body, schema=USER_PROFILE_SCHEMA)
    assert body["username"] == "emilys"


# 3. Get Products with Pagination & Query Params (GET)
@allure.feature("Products Catalog")
def test_03_get_products_pagination(api_context: APIRequestContext):
    response = api_context.get(
        "/products",
        params={"limit": 5, "skip": 0, "select": "title,price"},
    )
    assert response.status == 200
    body = response.json()
    assert len(body["products"]) == 5


# 4. Create New Product + JSON Schema Validation (POST)
@allure.feature("Products Catalog")
@allure.severity(allure.severity_level.CRITICAL)
def test_04_create_product(api_context: APIRequestContext):
    payload = {"title": "QA Automation Handbook", "price": 499}
    response = api_context.post("/products/add", data=payload)
    assert response.status in [200, 201]
    body = response.json()
    allure.attach(json.dumps(body, indent=2), name="Created Product Response", attachment_type=allure.attachment_type.JSON)
    validate(instance=body, schema=CREATED_PRODUCT_SCHEMA)
    assert body["title"] == "QA Automation Handbook"
    assert body["price"] == 499


# 5. Update Product Price (PATCH)
@allure.feature("Products Catalog")
def test_05_update_product(api_context: APIRequestContext):
    list_res = api_context.get("/products", params={"limit": 1})
    product_id = list_res.json()["products"][0]["id"]

    response = api_context.patch(
        f"/products/{product_id}",
        data={"title": "Updated QA Handbook", "price": 599},
    )
    assert response.status == 200
    body = response.json()
    assert body["title"] == "Updated QA Handbook"
    assert body["price"] == 599


# 6. Delete Product (DELETE)
@allure.feature("Products Catalog")
def test_06_delete_product(api_context: APIRequestContext):
    list_res = api_context.get("/products", params={"limit": 1})
    product_id = list_res.json()["products"][0]["id"]

    response = api_context.delete(f"/products/{product_id}")
    assert response.status == 200
    body = response.json()
    assert body["isDeleted"] is True
    assert "deletedOn" in body


# 7. Get Invalid Product - Negative Test (GET)
@allure.feature("Negative Scenarios")
def test_07_get_invalid_product(api_context: APIRequestContext):
    response = api_context.get("/products/999999")
    assert response.status == 404
    body = response.json()
    assert "not found" in body["message"].lower()


# 8. Parameterized Data-Driven Invalid Login Tests (POST)
@allure.feature("Negative Scenarios")
@pytest.mark.parametrize(
    "username, password, expected_message",
    [
        ("emilys", "wrongpassword123", "Invalid credentials"),
        ("unknown_user_999", "emilyspass", "Invalid credentials"),
        ("", "", "Username and password required"),
    ],
)
def test_08_invalid_login_data_driven(
    api_context: APIRequestContext, username: str, password: str, expected_message: str
):
    response = api_context.post(
        "/auth/login",
        data={"username": username, "password": password},
    )
    assert response.status == 400
    body = response.json()
    allure.attach(json.dumps(body, indent=2), name="Error Response", attachment_type=allure.attachment_type.JSON)
    assert expected_message in body["message"]



# from playwright.sync_api import APIRequestContext


# # 1. User Login (POST)
# def test_01_user_login(api_context: APIRequestContext):
#     response = api_context.post(
#         "/auth/login",
#         data={"username": "emilys", "password": "emilyspass"},
#     )
#     assert response.status == 200
#     body = response.json()
#     assert "accessToken" in body and len(body["accessToken"]) > 0


# # 2. Get Current Authenticated User (GET)
# def test_02_get_current_user(api_context: APIRequestContext, auth_headers: dict):
#     response = api_context.get("/auth/me", headers=auth_headers)
#     assert response.status == 200
#     body = response.json()
#     assert body["username"] == "emilys"


# # 3. Get Products with Pagination & Query Params (GET)
# def test_03_get_products_pagination(api_context: APIRequestContext):
#     response = api_context.get(
#         "/products",
#         params={"limit": 5, "skip": 0, "select": "title,price"},
#     )
#     assert response.status == 200
#     body = response.json()
#     assert len(body["products"]) == 5


# # 4. Create New Product (POST)
# def test_04_create_product(api_context: APIRequestContext):
#     payload = {"title": "QA Automation Handbook", "price": 499}
#     response = api_context.post("/products/add", data=payload)
#     assert response.status in [200, 201]
#     body = response.json()
#     assert body["title"] == "QA Automation Handbook"
#     assert body["price"] == 499


# # 5. Update Product Price (PATCH)
# def test_05_update_product(api_context: APIRequestContext):
#     list_res = api_context.get("/products", params={"limit": 1})
#     product_id = list_res.json()["products"][0]["id"]

#     response = api_context.patch(
#         f"/products/{product_id}",
#         data={"title": "Updated QA Handbook", "price": 599},
#     )
#     assert response.status == 200
#     body = response.json()
#     assert body["title"] == "Updated QA Handbook"
#     assert body["price"] == 599


# # 6. Delete Product (DELETE)
# def test_06_delete_product(api_context: APIRequestContext):
#     list_res = api_context.get("/products", params={"limit": 1})
#     product_id = list_res.json()["products"][0]["id"]

#     response = api_context.delete(f"/products/{product_id}")
#     assert response.status == 200
#     body = response.json()
#     assert body["isDeleted"] is True
#     assert "deletedOn" in body


# # 7. Get Invalid Product - Negative Test (GET)
# def test_07_get_invalid_product(api_context: APIRequestContext):
#     response = api_context.get("/products/999999")
#     assert response.status == 404
#     body = response.json()
#     assert "not found" in body["message"].lower()


# # 8. Invalid Login Credentials - Negative Test (POST)
# def test_08_invalid_login(api_context: APIRequestContext):
#     response = api_context.post(
#         "/auth/login",
#         data={"username": "emilys", "password": "wrongpassword123"},
#     )
#     assert response.status == 400
#     body = response.json()
#     assert "Invalid credentials" in body["message"]