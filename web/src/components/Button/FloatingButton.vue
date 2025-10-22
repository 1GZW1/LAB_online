<script setup>
import { ref, watch, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const isHovered = ref(false)
const displayText = ref('')
const fullText = '前往实验系统'
let animationTimer = null

const router = useRouter()
const userStore = useUserStore()

const handleClick = () => {
  // 未登入時不跳轉；若人臉已下發，可在首頁主按鈕處領取後再進入
  if (!userStore.isLoggedIn) return

  // 根据用户角色进行跳转
  if (userStore.isAdmin) {
    // 管理员用户跳转到聊天页面
    router.push('/chat')
  } else {
    // 普通用户跳转到实验页面
    router.push('/experiment')
  }
}

const startPrintAnimation = () => {
  let currentIndex = 0
  displayText.value = ''

  const printNextChar = () => {
    if (currentIndex < fullText.length) {
      displayText.value = fullText.slice(0, currentIndex + 1)
      currentIndex++
      animationTimer = setTimeout(printNextChar, 35)
    }
  }

  printNextChar()
}

// 监听悬停状态变化
watch(isHovered, (newVal) => {
  if (newVal) {
    startPrintAnimation()
  } else {
    if (animationTimer) {
      clearTimeout(animationTimer)
      animationTimer = null
    }
    displayText.value = ''
  }
})

// 组件卸载时清理定时器
onUnmounted(() => {
  if (animationTimer) clearTimeout(animationTimer)
})
</script>

<template>
  <div
    class="-translate-y-1/2 fixed top-1/2 right-0 z-50 flex transform"
    @mouseenter="isHovered = true"
    @mouseleave="isHovered = false"
  >
    <!-- 紧凑型按钮 -->
    <div
      class="group flex cursor-pointer items-center rounded-l-2xl bg-white transition-all duration-300"
      @click="handleClick"
    >
      <!-- 图标区域（左侧） -->
      <div class="relative flex items-center justify-center p-2">
        <img
          src="@/assets/pics/image.png"
          alt="实验系统入口"
          class="h-18 w-18 rounded-full border-3 border-white object-contain"
          :style="{
            filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.1))'
          }"
        />
      </div>

      <!-- 文字区域（右侧） -->
      <div
        class="flex items-center rounded-l-xl pr-1 font-semibold text-blue-600 transition-all duration-300"
        :style="{
          fontFamily: '华文新魏, STXinwei, serif',
          maxWidth: isHovered ? '180px' : '0',
          opacity: isHovered ? 1 : 0,
          overflow: 'hidden',
          whiteSpace: 'nowrap',
          textShadow: '0 1px 2px rgba(0,0,0,0.1)'
        }"
      >
        <span class="py-0 font-medium text-2xl">
          {{ displayText }}
          <!-- 打字光标效果 -->
          <span
            v-if="isHovered && displayText.length < fullText.length"
            class="ml-0.5 inline-block h-4 w-0.5 animate-pulse align-middle"
            :style="{
              background: '#ffffff',
              animation: 'blink 1s infinite'
            }"
          />
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes blink {
  0% {
    opacity: 1;
  }
  50% {
    opacity: 0;
  }
  100% {
    opacity: 1;
  }
}
</style>