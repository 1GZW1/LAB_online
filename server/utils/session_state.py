from typing import List, Dict, Optional, Set
import asyncio
from datetime import datetime, timedelta

# In-memory shared state for auth/session (single-process deployment)

# Cookie-based sessions: session_id -> { user_id, expire_at }
SESSIONS: Dict[str, Dict] = {}
SESSION_TTL_SECONDS: int = 24 * 60 * 60

# Kiosk mode: current globally logged-in user id
KIOSK_USER_ID: Optional[int] = None

# Server-Sent Events subscribers for logout push
SSE_SUBSCRIBERS: List[asyncio.Queue] = []

# Pending face-login items to be claimed by browser (optional)
PENDING_LOGINS: List[Dict] = []
PENDING_TTL_SECONDS: int = 600


# External jump-login flow: track userIDs that have been remotely logged out
EXTERNAL_LOGOUT_USER_IDS: Set[str] = set()

