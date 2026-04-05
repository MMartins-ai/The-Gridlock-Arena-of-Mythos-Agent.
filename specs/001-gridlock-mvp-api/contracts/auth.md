# Contract: Auth

**Feature**: `001-gridlock-mvp-api`  
**Domain**: Authentication  
**Public routes**: `POST /auth/register`, `POST /auth/login`  
**Implementation**: `app/schemas/auth.py`, `app/routers/auth.py`

---

## Schemas Pydantic v2

### `RegisterRequest`

```python
class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
```

### `LoginRequest`

```python
class LoginRequest(BaseModel):
    email: EmailStr
    password: str
```

### `TokenResponse`

```python
class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int  # segundos
```

### `UserResponse`

```python
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
```

---

## Endpoint Contracts

### `POST /auth/register`

| Campo | Valor |
|-------|-------|
| Auth | ❌ Público |
| Request body | `RegisterRequest` |
| Response 201 | `UserResponse` |
| Response 409 | `{"detail": "Username ou e-mail já cadastrado"}` |
| Response 422 | Pydantic validation errors |

### `POST /auth/login`

| Campo | Valor |
|-------|-------|
| Auth | ❌ Público |
| Request body | `LoginRequest` |
| Response 200 | `TokenResponse` |
| Response 401 | `{"detail": "Credenciais inválidas"}` |
| Response 422 | Pydantic validation errors |
