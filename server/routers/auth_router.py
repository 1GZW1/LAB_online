from fastapi import APIRouter, Depends, HTTPException, Request, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field # 引入 Field 以便对字段进行更细粒度的控制
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import asyncio
from typing import List, Dict, Optional
import uuid

from server.db_manager import db_manager
from server.models.user_model import User, OperationLog
from server.utils.auth_utils import AuthUtils
from server.utils.auth_middleware import get_db, get_current_user, get_admin_user, get_superadmin_user, oauth2_scheme

# 创建路由器
auth = APIRouter(prefix="/auth", tags=["auth"])

from server.utils.session_state import (
    PENDING_LOGINS,
    PENDING_TTL_SECONDS,
    SSE_SUBSCRIBERS,
    SESSIONS,
    SESSION_TTL_SECONDS,
    EXTERNAL_LOGOUT_USER_IDS,
)
from server.utils import session_state as _sess

# --- Pydantic 请求和响应模型 ---

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str
    role: str
    organization: Optional[str] = None # 在Token响应中包含organization

class UserRegister(BaseModel):
    """
    用于用户注册的请求模型，包含用户名、密码和机构名称。
    普通用户注册时，机构名称是必填的。w
    """
    username: str
    password: str
    organization: str = Field(..., min_length=1, max_length=100, description="用户所在机构名称") # 明确为必填，并可添加长度限制

    class Config:
        schema_extra = {
            "example": {
                "username": "newuser",
                "password": "strongpassword123",
                "organization": "我的公司名称"
            }
        }

class UserCreate(BaseModel):
    """
    用于管理员创建用户的请求模型。
    管理员创建普通用户时，机构名称可根据需求设置。
    """
    username: str
    password: str
    role: str = "user"
    organization: Optional[str] = None # 管理员创建用户时，机构名称可以为可选

class UserUpdate(BaseModel):
    """
    用于更新用户信息的请求模型。
    """
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    organization: Optional[str] = None # 更新用户时，可更新机构名称

class UserResponse(BaseModel):
    """
    用户信息的响应模型。
    """
    id: int
    username: str
    role: str
    organization: Optional[str] = None # 在用户信息响应中包含organization
    created_at: str
    last_login: Optional[str] = None

class InitializeAdmin(BaseModel):
    """
    用于系统初始化创建超级管理员的请求模型。
    超级管理员不强制要求填写机构名称。
    """
    username: str
    password: str

# --- 辅助函数：记录操作日志 ---
def log_operation(db: Session, user_id: int, operation: str, details: str = None, request: Request = None):
    ip_address = None
    if request:
        ip_address = request.headers.get("X-Forwarded-For") or request.client.host if request.client else None

    log = OperationLog(
        user_id=user_id,
        operation=operation,
        details=details,
        ip_address=ip_address
    )
    db.add(log)
    db.commit()
    db.refresh(log)

# --- 路由：登录获取令牌 ---
@auth.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    request: Request = Request
):
    user = db.query(User).filter(User.username == form_data.username).first()

    if not user or not AuthUtils.verify_password(user.password_hash, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user.last_login = datetime.now()
    db.commit()
    db.refresh(user)

    # 把 token 版本號寫入 JWT，支援強制登出
    token_data = {"sub": str(user.id), "ver": user.token_version}
    access_token = AuthUtils.create_access_token(token_data)

    log_operation(db, user.id, "登录", details=f"用户 {user.username} 成功登录", request=request)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "organization": user.organization
    }


# --- 路由：人臉設備觸發的登錄 ---
class FaceLoginPayload(BaseModel):
    username: str
    password: str


@auth.post("/face-login", response_model=Token)
async def face_login(payload: FaceLoginPayload, db: Session = Depends(get_db), request: Request = Request):
    """
    供人臉識別硬體回調：傳入 username/password 完成登錄並回傳 Token。
    """
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not AuthUtils.verify_password(user.password_hash, payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    user.last_login = datetime.now()
    db.commit()
    db.refresh(user)

    token_data = {"sub": str(user.id), "ver": user.token_version}
    access_token = AuthUtils.create_access_token(token_data)

    response_obj = {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "organization": user.organization,
    }

    # 追加到待領取 Token 佇列（前端 Home 點擊時拉取）
    PENDING_LOGINS.append({
        **response_obj,
        "expire_at": (datetime.utcnow() + timedelta(seconds=PENDING_TTL_SECONDS))
    })

    log_operation(db, user.id, "人脸登录", details=f"用户 {user.username} 通过人脸识别设备登录", request=request)

    # 啟用 Kiosk 模式：將此用戶設為全域登入（無需 token/cookie）
    _sess.KIOSK_USER_ID = user.id

    return response_obj


# --- 路由：外部跳轉免密登入（可選）---
class ExternalLoginPayload(BaseModel):
    userID: str
    userName: str
    uuid: str | None = None


@auth.post("/external-login")
async def external_jump_login(payload: ExternalLoginPayload, db: Session = Depends(get_db)):
    """外部跳轉免密登入：若提供的 userName 存在，直接設置 Kiosk 全域登入並返回用戶資訊。
    注意：此端點僅供跳轉場景，無密碼校驗，請在可信網段使用。
    """
    user = db.query(User).filter(User.username == payload.userName).first()
    if not user:
        # 若不存在則自動建立普通用戶（無需密碼登入，僅供跳轉場景）
        try:
            hashed_pw = AuthUtils.hash_password(str(payload.userID or ""))
        except Exception:
            hashed_pw = AuthUtils.hash_password("external_login")
        user = User(
            username=payload.userName,
            password_hash=hashed_pw,
            role="user",
            organization=None,
            last_login=datetime.now()
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    # 設置 Kiosk 全域登入
    _sess.KIOSK_USER_ID = user.id

    # 同時建立 Cookie 會話，讓後續 API 可通過 Cookie 驗證
    sid = str(uuid.uuid4())
    SESSIONS[sid] = {
        "user_id": user.id,
        "expire_at": datetime.utcnow() + timedelta(seconds=SESSION_TTL_SECONDS)
    }
    from fastapi.responses import JSONResponse
    resp = JSONResponse({
        "logged_in": True,
        "user": {"user_id": user.id, "username": user.username, "role": user.role}
    })
    resp.set_cookie(
        key="lab_session",
        value=sid,
        httponly=True,
        samesite="lax",
        max_age=SESSION_TTL_SECONDS,
        path="/"
    )
    return resp


# --- 路由：人臉設備觸發的登出（強制失效） ---
class FaceLogoutPayload(BaseModel):
    username: str


@auth.post("/face-logout", response_model=dict)
async def face_logout(payload: FaceLogoutPayload, db: Session = Depends(get_db), request: Request = Request):
    """
    供人臉識別硬體回調：強制讓指定用戶的現有 Token 失效（token_version + 1）。
    """
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    user.token_version = int(user.token_version or 0) + 1
    db.commit()
    db.refresh(user)

    log_operation(db, user.id, "人脸登出", details=f"用户 {user.username} 被人脸识别设备强制登出", request=request)

    # 發送 SSE 強制登出事件
    for q in list(SSE_SUBSCRIBERS):
        try:
            q.put_nowait('{"event":"logout","username":"%s"}' % user.username)
        except Exception:
            pass

    # 使該用戶所有 Cookie 會話失效
    for sid, sess in list(SESSIONS.items()):
        if sess.get("user_id") == user.id:
            SESSIONS.pop(sid, None)

    # 清除 Kiosk 全域登入
    global KIOSK_USER_ID
    if KIOSK_USER_ID == user.id:
        KIOSK_USER_ID = None

    return {"success": True}


# --- 路由：外部跳轉案例的遠端登出（按 userID） ---
class ExternalLogoutByIdPayload(BaseModel):
    userID: str
    userName: Optional[str] = None


@auth.post("/external-logout", response_model=dict)
async def external_logout_by_user_id(
    payload: ExternalLogoutByIdPayload,
    db: Session = Depends(get_db),
    request: Request = Request
):
    """跳轉案例：外部服務按 userID 觸發登出。
    擴充：同時清除 Kiosk/會話/待領取，並讓舊 JWT 作廢（若提供 userName）。
    """
    try:
        uid = str(payload.userID)
        EXTERNAL_LOGOUT_USER_IDS.add(uid)

        # 儘量精準清理指定使用者的狀態
        try:
            if payload.userName:
                user = db.query(User).filter(User.username == payload.userName).first()
                if user:
                    # 1) 讓舊 JWT 作廢
                    user.token_version = int(user.token_version or 0) + 1
                    db.commit()
                    db.refresh(user)

                    # 2) 清理該使用者的 Cookie 會話
                    for sid, sess in list(SESSIONS.items()):
                        if sess.get("user_id") == user.id:
                            SESSIONS.pop(sid, None)

                    # 3) 清除待領取（face-login 佇列）
                    try:
                        for i in list(range(len(PENDING_LOGINS)))[::-1]:
                            if PENDING_LOGINS[i].get("user_id") == user.id:
                                PENDING_LOGINS.pop(i)
                    except Exception:
                        pass

                    # 4) 若該用戶被設為 Kiosk，全域登出
                    if _sess.KIOSK_USER_ID == user.id:
                        _sess.KIOSK_USER_ID = None

                    # 記錄操作日誌
                    log_operation(db, user.id, "外部登出", details=f"userID={uid}, username={payload.userName}", request=request)
            else:
                # 無使用者名時，至少清除 Kiosk，避免首頁自動登入
                _sess.KIOSK_USER_ID = None
        except Exception:
            pass

        # 推送針對性的 SSE 強制登出事件（攜帶 userID / userName）
        try:
            for q in list(SSE_SUBSCRIBERS):
                try:
                    payload_obj = {"event": "logout", "userID": uid}
                    if payload.userName:
                        payload_obj["username"] = payload.userName
                    import json as _json
                    q.put_nowait(_json.dumps(payload_obj, ensure_ascii=False))
                except Exception:
                    pass
        except Exception:
            pass

        return {"success": True}
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid userID")


@auth.get("/pending-token", response_model=Token)
async def get_pending_token():
    """前端（Home頁）點擊時拉取一次性 Token，若未準備好則 404。"""
    # 移除過期的
    now = datetime.utcnow()
    while PENDING_LOGINS and PENDING_LOGINS[0].get("expire_at") < now:
        PENDING_LOGINS.pop(0)

    if not PENDING_LOGINS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="无可用登录")

    # 取最早的一筆
    item = PENDING_LOGINS.pop(0)
    token_payload = {k: v for k, v in item.items() if k != "expire_at"}
    return token_payload


from fastapi.responses import StreamingResponse


async def _sse_event_stream(queue: asyncio.Queue):
    try:
        while True:
            data = await queue.get()
            yield f"data: {data}\n\n"
    except asyncio.CancelledError:
        return


@auth.get("/logout-events")
async def logout_events():
    """SSE: 推送強制登出事件（無需輪詢）。"""
    queue: asyncio.Queue = asyncio.Queue()
    SSE_SUBSCRIBERS.append(queue)

    async def stream():
        try:
            async for chunk in _sse_event_stream(queue):
                yield chunk
        finally:
            if queue in SSE_SUBSCRIBERS:
                SSE_SUBSCRIBERS.remove(queue)

    return StreamingResponse(stream(), media_type="text/event-stream")


@auth.get("/face-session")
async def claim_face_session(response: Request):
    """
    前端 Home 點擊時調用：
      - 若存在待領取佇列，為當前瀏覽器建立 Cookie 會話並返回用戶資料
      - 若無待領取，返回 logged_in=False
    """
    # 清理過期 pending
    now = datetime.utcnow()
    while PENDING_LOGINS and PENDING_LOGINS[0].get("expire_at") < now:
        PENDING_LOGINS.pop(0)

    if not PENDING_LOGINS:
        return {"logged_in": False}

    item = PENDING_LOGINS.pop(0)
    user_id = item.get("user_id")
    username = item.get("username")
    role = item.get("role")

    # 建立 Cookie 會話
    sid = str(uuid.uuid4())
    SESSIONS[sid] = {
        "user_id": user_id,
        "expire_at": datetime.utcnow() + timedelta(seconds=SESSION_TTL_SECONDS)
    }

    # 設置 HttpOnly Cookie
    from fastapi.responses import JSONResponse
    resp = JSONResponse({
        "logged_in": True,
        "user": {"user_id": user_id, "username": username, "role": role}
    })
    resp.set_cookie(
        key="lab_session",
        value=sid,
        httponly=True,
        samesite="lax",
        max_age=SESSION_TTL_SECONDS,
        path="/"
    )
    return resp


@auth.get("/external-login-status")
async def external_login_status(user_id: str):
    """跳轉案例：供前端輪詢，判斷指定 user_id 是否被遠端登出。
    返回 { logged_in: bool }
    """
    uid = str(user_id)
    if uid in EXTERNAL_LOGOUT_USER_IDS:
        # 一次性消費，避免後續新登入被舊標記影響
        EXTERNAL_LOGOUT_USER_IDS.discard(uid)
        return {"logged_in": False}
    return {"logged_in": True}


@auth.get("/kiosk-status")
async def kiosk_status(db: Session = Depends(get_db)):
    """返回當前是否存在 Kiosk 全域登入用戶，供前端自動設登入狀態。"""
    from server.utils import session_state as _sess
    if _sess.KIOSK_USER_ID is None:
        return {"logged_in": False}
    user = db.query(User).filter(User.id == _sess.KIOSK_USER_ID).first()
    if not user:
        return {"logged_in": False}
    return {"logged_in": True, "user": {"user_id": user.id, "username": user.username, "role": user.role}}

# --- 路由：校验是否需要初始化管理员 ---
@auth.get("/check-first-run")
async def check_first_run():
    is_first_run = db_manager.check_first_run()
    return {"first_run": is_first_run}

# --- 路由：初始化管理员账户 ---
@auth.post("/initialize", response_model=Token)
async def initialize_admin(
    admin_data: InitializeAdmin,
    db: Session = Depends(get_db),
    request: Request = Request
):
    if not db_manager.check_first_run():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="系统已经初始化，无法再次创建初始管理员",
        )

    hashed_password = AuthUtils.hash_password(admin_data.password)

    new_admin = User(
        username=admin_data.username,
        password_hash=hashed_password,
        role="superadmin",
        organization=None, # 超级管理员不强制填写机构名称，这里设置为None
        last_login=datetime.now()
    )

    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)

    token_data = {"sub": str(new_admin.id)}
    access_token = AuthUtils.create_access_token(token_data)

    log_operation(db, new_admin.id, "系统初始化", "创建超级管理员账户", request)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": new_admin.id,
        "username": new_admin.username,
        "role": new_admin.role,
        "organization": new_admin.organization
    }

# --- 路由：用户注册 ---
@auth.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserRegister, # 使用 UserRegister 模型，它强制要求 organization 字段
    db: Session = Depends(get_db),
    request: Request = Request
):
    """
    注册新用户到系统。
    注册用户默认角色为 'user'，并强制要求填写机构名称。
    """
    db_user = db.query(User).filter(User.username == user_data.username).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    hashed_password = AuthUtils.hash_password(user_data.password)

    new_user = User(
        username=user_data.username,
        password_hash=hashed_password,
        role="user", # 注册用户默认角色为 'user'
        organization=user_data.organization # 保存用户提供的机构名称
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    log_operation(
        db,
        new_user.id,
        "用户注册",
        f"新用户 '{new_user.username}' (机构: {new_user.organization}) 注册成功",
        request
    )

    return {"message": "用户注册成功，请登录！"}


# --- 路由：获取当前用户信息 ---
@auth.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user.to_dict()

# --- 路由：创建新用户（管理员权限） ---
@auth.post("/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate, # 使用UserCreate模型
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )

    hashed_password = AuthUtils.hash_password(user_data.password)

    if user_data.role == "superadmin" and current_user.role != "superadmin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有超级管理员才能创建超级管理员账户",
        )

    if current_user.role == "admin" and user_data.role != "user":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="管理员只能创建普通用户账户",
        )

    new_user = User(
        username=user_data.username,
        password_hash=hashed_password,
        role=user_data.role,
        organization=user_data.organization # 保存机构名称
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    log_operation(
        db,
        current_user.id,
        "创建用户",
        f"创建用户: {user_data.username}, 角色: {user_data.role}, 机构: {user_data.organization or '无'}",
        request
    )

    return new_user.to_dict()

# --- 路由：获取所有用户（管理员权限） ---
@auth.get("/users", response_model=list[UserResponse])
async def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    users = db.query(User).offset(skip).limit(limit).all()
    return [user.to_dict() for user in users]

# --- 路由：获取特定用户信息（管理员权限） ---
@auth.get("/users/{user_id}", response_model=UserResponse)
async def read_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    return user.to_dict()

# --- 路由：更新用户信息（管理员权限） ---
@auth.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    if user.role == "superadmin" and current_user.role != "superadmin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有超级管理员才能修改超级管理员账户",
        )

    if user.role == "superadmin" and user_data.role and user_data.role != "superadmin" and current_user.id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="不能降级超级管理员账户",
        )

    update_details = []

    if user_data.username is not None:
        existing_user = db.query(User).filter(User.username == user_data.username, User.id != user_id).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在",
            )
        user.username = user_data.username
        update_details.append(f"用户名: {user_data.username}")

    if user_data.password is not None:
        user.password_hash = AuthUtils.hash_password(user_data.password)
        update_details.append("密码已更新")

    if user_data.role is not None:
        user.role = user_data.role
        update_details.append(f"角色: {user_data.role}")

    if user_data.organization is not None:
        user.organization = user_data.organization
        update_details.append(f"机构: {user_data.organization}")

    db.commit()
    db.refresh(user)

    log_operation(
        db,
        current_user.id,
        "更新用户",
        f"更新用户ID {user_id}: {', '.join(update_details)}",
        request
    )

    return user.to_dict()

# --- 路由：删除用户（管理员权限） ---
@auth.delete("/users/{user_id}", response_model=dict)
async def delete_user(
    user_id: int,
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    if user.role == "superadmin":
        if current_user.role != "superadmin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有超级管理员才能删除超级管理员账户",
            )

        superadmin_count = db.query(User).filter(User.role == "superadmin").count()
        if superadmin_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能删除最后一个超级管理员账户",
            )

    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户",
        )

    log_operation(
        db,
        current_user.id,
        "删除用户",
        f"删除用户: {user.username}, ID: {user.id}, 角色: {user.role}, 机构: {user.organization or '无'}",
        request
    )

    db.delete(user)
    db.commit()

    return {"success": True, "message": "用户已删除"}