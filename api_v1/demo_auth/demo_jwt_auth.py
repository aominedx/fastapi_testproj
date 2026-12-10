from jwt.exceptions import InvalidTokenError
from users.schemas import UserSchema
from auth import utils_jwt as auth_utils
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Form,
    status,
)
from pydantic import BaseModel
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
    OAuth2PasswordBearer,
)

# http_bearer = HTTPBearer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/jwt/login")

router = APIRouter(prefix="/jwt", tags=["JWT"])


class TokenInfo(BaseModel):
    access_token: str
    token_type: str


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


def validate_auth_user(
    username: str = Form(),
    password: str = Form(),
):
    unauth_ext = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid login or password"
    )
    if not (user := users_db.get(username)):
        raise unauth_ext

    if not auth_utils.validate_password(
        password=password,
        hashed_password=user.password,
    ):
        raise unauth_ext

    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )

    return user


def get_current_token_payload(
    # credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
    token: str = Depends(oauth2_scheme),
) -> UserSchema:
    # token = credentials.credentials
    try:
        payload = auth_utils.decode_jwt(jwt_token=token)

    except InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )  # лучше не передавать полностью ошибку (небезопасно)
    return payload


def get_current_auth_user(
    payload: dict = Depends(get_current_token_payload),
) -> UserSchema:
    username: str | None = payload.get("sub")
    if user := users_db.get(username):
        return user
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
    )


def get_current_active_auth_user(
    user: UserSchema = Depends(get_current_auth_user),
) -> UserSchema:
    if user.active:
        return user
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )


@router.post("/login", response_model=TokenInfo)
def auth_user(user: UserSchema = Depends(validate_auth_user)):
    jwt_payload = {
        "sub": user.username,
        "username": user.username,
        "email": user.email,
    }
    access_token = auth_utils.encode_jwt(payload=jwt_payload)
    return TokenInfo(
        access_token=access_token,
        token_type="Bearer",
    )


@router.get("/users/me/")
def auth_user_check_self_info(
    payload: dict = Depends(get_current_token_payload),
    user: UserSchema = Depends(get_current_active_auth_user),
):
    iat_user = payload.get("iat")
    return {
        "username": user.username,
        "email": user.email,
        "logged_in_at": iat_user,
    }
