from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.domain.enums import RoleName
from app.infrastructure.models import Role, User
from app.infrastructure.repositories import RoleRepository, UserRepository
from app.infrastructure.security import create_access_token, get_password_hash, verify_password


class AuthService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)
        self.roles = RoleRepository(db)

    def ensure_default_roles(self) -> None:
        defaults = {
            RoleName.ADMIN: "System administrator",
            RoleName.HR: "HR manager",
            RoleName.EMPLOYEE: "Regular employee",
        }
        for role_name, desc in defaults.items():
            if not self.roles.get_by_name(role_name):
                self.roles.add(Role(name=role_name, description=desc))

    def register(self, payload: RegisterRequest) -> User:
        if self.users.get_by_email(payload.email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        role = self.roles.get_by_name(payload.role)
        if not role:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role does not exist")

        user = User(
            email=payload.email,
            hashed_password=get_password_hash(payload.password),
            role_id=role.id,
        )
        return self.users.add(user)

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.users.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

        token = create_access_token(subject=str(user.id), role=user.role.name.value)
        return TokenResponse(access_token=token)
