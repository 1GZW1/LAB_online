<template>
  <div class="home-container">
    <div class="hero-section">
      <div class="glass-header">
        <div class="logo">
          <!-- 注释掉原来的logo，与原项目保持一致 -->
          <!-- <img src="/favicon.svg" alt="江南语析" class="logo-img" />
          <span style="font-size: 1.3rem; font-weight: bold">江南语析</span> -->
        </div>

        <!-- <div class="github-link">
          <a href="https://github.com/xerrors/Yuxi-Know" target="_blank">
            <svg height="24" width="24" viewBox="0 0 16 16" version="1.1">
              <path fill-rule="evenodd"
                d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z">
              </path>
            </svg>
            <span class="stars-count">{{ isLoadingStars ? '加载中...' : githubStars }} ⭐</span>
          </a>
        </div> -->
      </div>

      <div class="hero-content">
        <h1 class="title">{{ title }}</h1>
        <div class="description">
          <p class="subtitle">图像表达-场景图生成实验</p>
          <p class="features">
            <!-- <span>📚 灵活知识库</span>
            <span>🕸️ 创新视觉推理</span>
            <span>🤖 多模型助手支持</span> -->
            <span>📚 层级化表达</span>
            <span>🕸️ 场景图生成</span>
            <span>🤖 智能助教支持</span>
          </p>
        </div>
        <button class="start-button" @click="goToChat">开启实验之旅</button>
      </div>
    </div>
   
    <div class="preview-section">
      <div class="preview-container">
        <img src="/brain.png" alt="系统预览" />
        <div class="preview-overlay">
          <div class="overlay-content">
            <h3>强大的视觉推理</h3>
            <p>模拟脑思考，提供更准确、更具解释性的回答</p>
          </div>
        </div>
      </div>
    </div>
    <div class="preview-section">
      <div class="preview-container">
        <img src="/areas.png" alt="系统预览" />
        <div class="preview-overlay">
          <div class="overlay-content">
            <h3>适用范围广</h3>
            <p>涵盖各个领域的视觉推理</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 浮动按钮 -->

    <footer>
      <p>© 西电广研院励学楼518 人工智能创新实验室</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { chatApi } from '@/apis/auth_api'
import { experimentApi } from '@/apis/experiment_api'


const title = ref('人工智能创新实验课')
const router = useRouter()
const userStore = useUserStore()
const githubStars = ref(0)
const isLoadingStars = ref(false)





// 點擊：未Login時不跳轉；若人臉已下發可領取一次性Token後再跳轉B類型
const goToChat = async () => {
  try {
    if (!userStore.isLoggedIn) {
      // 嘗試領取一次性 Token（人臉設備已完成認證時）
      try {
        await userStore.claimPendingToken()
      } catch (e) {
        // 暫無可用登入 -> 不動作
        return
      }
    }

    // 已登入：優先跳 B 類型詳情
    const list = await experimentApi.getExperimentsByType('B')
    if (Array.isArray(list) && list.length > 0) {
      router.push({ name: 'ExperimentDetail', params: { id: list[0].id } })
      return
    }
    router.push('/experiment')
  } catch (e) {
    return
  }
}

// 获取GitHub stars数量
const fetchGithubStars = async () => {
  try {
    isLoadingStars.value = true
    const response = await fetch('https://api.github.com/repos/xerrors/Yuxi-Know')
    const data = await response.json()
    githubStars.value = data.stargazers_count
  } catch (error) {
    console.error('获取GitHub stars失败:', error)
  } finally {
    isLoadingStars.value = false
  }
}

onMounted(() => {
  fetchGithubStars()
  // 若後端已有 Kiosk 全域登入，首頁自動設為已登入，避免必須先手動領取
  if (localStorage.getItem('skip_kiosk_autologin') === '1') {
    localStorage.removeItem('skip_kiosk_autologin')
    return
  }
  fetch('/api/auth/kiosk-status', { credentials: 'include' })
    .then((r) => r.json())
    .then((d) => {
      if (d.logged_in) {
        // 直接把本地狀態設為登入（使用 cookie 會話）
        userStore.token = 'cookie_session'
        userStore.userId = d.user.user_id
        userStore.username = d.user.username
        userStore.userRole = d.user.role
        localStorage.setItem('user_token', 'cookie_session')
        localStorage.setItem('user_id', d.user.user_id)
        localStorage.setItem('username', d.user.username)
        localStorage.setItem('user_role', d.user.role)
      }
    })
})
</script>

<style lang="less" scoped>
.home-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  color: #333;
  background: linear-gradient(135deg, #f5f7fa, #e2e8f0, #f0f4f8, #eef2f7);
  background-size: 400% 400%;
  animation: gradientBackground 15s ease infinite;
}

@keyframes gradientBackground {
  0% {
    background-position: 0% 50%;
  }

  50% {
    background-position: 100% 50%;
  }

  100% {
    background-position: 0% 50%;
  }
}

.glass-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  padding: 1.2rem 2rem;
  background-color: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.logo {
  display: flex;
  align-items: center;
  font-size: 1.4rem;
  font-weight: bold;
  color: var(--main-color, #333);

  .logo-img {
    height: 2rem;
    margin-right: 0.6rem;
  }
}

.github-link a {
  display: flex;
  align-items: center;
  text-decoration: none;
  color: #333;
  padding: 0.6rem 1.2rem;
  border-radius: 2rem;
  background-color: rgba(255, 255, 255, 0.4);
  transition: all 0.3s ease;

  &:hover {
    background-color: rgba(255, 255, 255, 0.6);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  }

  svg {
    margin-right: 8px;
  }

  .stars-count {
    font-weight: 600;
  }
}

.hero-section {
  height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  padding: 0 2rem;
}

.hero-content {
  max-width: 800px;
}

.title {
  font-size: 4rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  background: linear-gradient(45deg, #333, #666);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.description {
  margin-bottom: 2.5rem;
}

.subtitle {
  font-size: 1.5rem;
  font-weight: 500;
  margin-bottom: 1.5rem;
  color: #555;
}

.features {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  font-size: 1.1rem;

  span {
    padding: 0.5rem 1rem;
    background-color: rgba(255, 255, 255, 0.6);
    border-radius: 2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  }
}

.start-button {
  padding: 1rem 3rem;
  font-size: 1.2rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, var(--main-color), var(--main-color-dark));
  border: none;
  border-radius: 3rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 7px 20px rgba(0, 0, 0, 0.15);
    background: linear-gradient(135deg, #5a7dc5, #203156);
  }

  &:active {
    transform: translateY(-1px);
  }
}

.preview-section {
  padding: 2rem 2rem;
  display: flex;
  justify-content: center;
}

.preview-container {
  position: relative;
  max-width: 1000px;
  overflow: hidden;
  border-radius: 1rem;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);

    .preview-overlay {
      opacity: 1;
    }
  }

  img {
    width: 100%;
    height: auto;
    display: block;
    transition: transform 0.5s ease;
  }

  .preview-overlay {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background: linear-gradient(to top, rgba(0, 0, 0, 0.7), transparent);
    padding: 2rem;
    opacity: 0.8;
    transition: opacity 0.3s ease;

    .overlay-content {
      color: white;

      h3 {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
      }

      p {
        font-size: 1rem;
        opacity: 0.9;
      }
    }
  }
}

footer {
  margin-top: auto;
  text-align: center;
  padding: 2rem;
  color: #666;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .glass-header {
    padding: 1rem;
  }

  .logo {
    font-size: 1.2rem;
  }

  .title {
    font-size: 2.5rem;
  }

  .subtitle {
    font-size: 1.2rem;
  }

  .features {
    flex-direction: column;
    gap: 0.8rem;
  }

  .start-button {
    padding: 0.8rem 2rem;
    font-size: 1rem;
  }

  .preview-section {
    padding: 3rem 1rem;
  }
}
</style>
