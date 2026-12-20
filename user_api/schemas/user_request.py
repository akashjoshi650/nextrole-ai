from pydantic import BaseModel


# What a client is ALLOWED to send when signing up.
# There is deliberately no `role` field: Pydantic ignores fields that aren't
# listed here, so if someone sends "role": "admin" it is silently dropped.
# Permissions are decided by the server, never by the client.
class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str = ""  # optional, matches the signup form
    password: str
    phone_number: str


class LoginForTokenAcessRequest(BaseModel):
    username: str
    password: str
    method: str