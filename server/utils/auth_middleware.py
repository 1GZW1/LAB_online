from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
import re

from server.db_manager import db_manager
from server.models.user_model import User
from server.utils.auth_utils import AuthUtils
from datetime import datetime
from server.utils import session_state as _sess

# 定义OAuth2密码承载器，指定token URL
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)

# 公开路径列表，无需登录即可访问
PUBLIC_PATHS = [
    r"^/api/auth/token$",            # 登录
    r"^/api/auth/check-first-run$",  # 检查是否首次运行
    r"^/api/auth/initialize$",       # 初始化系统
    r"^/api/auth/face-login$",       # 人脸登录
    r"^/api/auth/face-logout$",      # 人脸登出
    r"^/api/auth/face-session$",     # 领取会话（Cookie）
    r"^/api/auth/logout-events$",    # SSE 登出事件
    r"^/api/auth/kiosk-status$",     # Kiosk 登入状态
    r"^/api/auth/external-logout$",  # 外部跳轉：遠端登出
    r"^/api/auth/external-login-status$",  # 外部跳轉：檢查狀態
    r"^/api/auth/external-login$",   # 外部跳轉：設置會話/全域登入
    r"^/api$",                      # Health Check
    r"^/api/login$",                # 登录页面
    r"^/api/experiments/by-type$",  # 允許未登入查看實驗類型列表
]

# 获取数据库会话
def get_db():
    db = db_manager.get_session()
    try:
        yield db
    finally:
        db.close()

# 获取当前用户
async def get_current_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # 允许无token访问公开路径
    if token is None:
        # 嘗試使用 Cookie 會話
        # 注意：這裡無法直接獲取 Request，只在依賴中處理，改到 get_required_user 中補齊
        return None

    try:
        # 验证token
        payload = AuthUtils.verify_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        # 無效或解析失敗則忽略，交由 Cookie/Kiosk 檢查
        return None
    except ValueError:
        # 令牌過期或無效：忽略，交由 Cookie/Kiosk 檢查
        return None

    # 查找用户
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    # 比對 token 版本，實現強制登出
    token_version_in_jwt = 0
    try:
        token_version_in_jwt = int(payload.get("ver", 0))
    except Exception:
        token_version_in_jwt = 0

    if user.token_version != token_version_in_jwt:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

# 获取已登录用户（抛出401如果未登录）
async def get_required_user(
    request: Request,
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user is not None:
        return user

    # 若啟用 Kiosk 全域登入，直接放行
    if _sess.KIOSK_USER_ID is not None:
        u = db.query(User).filter(User.id == _sess.KIOSK_USER_ID).first()
        if u:
            return u

    # 嘗試 Cookie 會話
    sid = request.cookies.get('lab_session')
    if sid:
        sess = _sess.SESSIONS.get(sid)
        if sess and (not sess.get('expire_at') or sess['expire_at'] >= datetime.utcnow()):
            user_id = sess.get('user_id')
            u = db.query(User).filter(User.id == user_id).first()
            if u:
                return u
        else:
            # 過期則刪除
            _sess.SESSIONS.pop(sid, None)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="请登录后再访问",
        headers={"WWW-Authenticate": "Bearer"},
    )

# 获取管理员用户
async def get_admin_user(current_user: User = Depends(get_required_user)):
    if current_user.role not in ["admin", "superadmin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return current_user

# 获取超级管理员用户
async def get_superadmin_user(current_user: User = Depends(get_required_user)):
    if current_user.role != "superadmin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要超级管理员权限",
        )
    return current_user

# 检查路径是否为公开路径
def is_public_path(path: str) -> bool:
    path = path.rstrip('/')  # 去除尾部斜杠以便于匹配
    for pattern in PUBLIC_PATHS:
        if re.match(pattern, path):
            return True
    return False
