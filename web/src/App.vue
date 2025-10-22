<script setup>
import { themeConfig } from '@/assets/theme'
import { onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'

const userStore = useUserStore()
let es = null
const router = useRouter()
let externalCheckTimer = null

onMounted(() => {
  // 使用 SSE 接收強制登出事件
  try {
    es = new EventSource('/api/auth/logout-events')
    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data || '{}')
        if (data.event === 'logout') {
          if (userStore.isLoggedIn) {
            userStore.logout()
            // 記錄一次，避免首頁立即自動登入
            localStorage.setItem('skip_kiosk_autologin', '1')
            window.location.href = '/'
          }
        }
      } catch {}
    }
  } catch {}

  // 支援跳轉式登入：讀取 ?data= 的 URL-safe Base64，直接調用原有帳密登入（帳號=userName，密碼=userID）
  try {
    const urlParams = new URLSearchParams(window.location.search)
    const encodedData = urlParams.get('data')
    if (encodedData) {
      // Base64(URL-safe) 解碼為 UTF-8 字串，避免中文亂碼
      const b64 = encodedData.replace(/-/g, '+').replace(/_/g, '/')
      const raw = atob(b64)
      const bytes = Uint8Array.from(raw, (c) => c.charCodeAt(0))
      const decodedStr = new TextDecoder('utf-8').decode(bytes)
      const received = JSON.parse(decodedStr || '{}')
      if (received && (received.userID || received.userName)) {
        userStore
          .login({ username: received.userName, password: String(received.userID || '') })
          .then(() => router.push('/'))
          .catch(() => {})
      }
      // 用完一次，移除網址上的 ?data 參數，避免後續又被重新觸發
      try {
        const url = new URL(window.location.href)
        url.searchParams.delete('data')
        window.history.replaceState({}, document.title, url.pathname + url.search)
      } catch {}
    }
  } catch {}

  // 啟動外部登入狀態輪詢（若已外部登入）
  try {
    externalCheckTimer = setInterval(async () => {
      try {
        if (userStore.isLoggedIn && localStorage.getItem('user_token') === 'external_jump') {
          const res = await userStore.checkLogin()
          if (!res?.data?.logged_in) {
            userStore.logout()
            window.location.href = '/'
          }
        }
      } catch {}
    }, 5000)
  } catch {}
})

onBeforeUnmount(() => {
  if (es) es.close()
  if (externalCheckTimer) clearInterval(externalCheckTimer)
})
</script>
<template>
  <a-config-provider :theme="themeConfig">
    <router-view />
  </a-config-provider>
</template>
