from auth import utils_jwt as auth_utils
from users.schemas import UserSchema

John = UserSchema(
    username="John",
    password=auth_utils.hash_password("qwerty"),
    email="john@example.com",
)
Sam = UserSchema(
    username="Sam",
    password=auth_utils.hash_password("qwerty"),
)
users_db: dict[str, UserSchema] = {
    John.username: John,
    Sam.username: Sam,
}
