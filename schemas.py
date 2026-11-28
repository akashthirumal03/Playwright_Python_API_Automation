# JSON Schema contract for GET /auth/me
USER_PROFILE_SCHEMA = {
    "type": "object",
    "required": ["id", "username", "email", "firstName", "lastName"],
    "properties": {
        "id": {"type": "integer"},
        "username": {"type": "string"},
        "email": {"type": "string"},
        "firstName": {"type": "string"},
        "lastName": {"type": "string"},
    },
}

# JSON Schema contract for POST /products/add
CREATED_PRODUCT_SCHEMA = {
    "type": "object",
    "required": ["id", "title", "price"],
    "properties": {
        "id": {"type": "integer"},
        "title": {"type": "string"},
        "price": {"type": "number"},
    },
}