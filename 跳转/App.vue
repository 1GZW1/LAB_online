<template>
  <Layout />
</template>

<script setup>
import Layout from '@/components/Layout/Layout.vue'
import { useGlobalStore } from '@/store/index'
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { watch ,ref} from 'vue'
// 使用 store
const globalStore = useGlobalStore()
const ifcheckLoginStart = ref(false)

// 使用 router
const router = useRouter()

// 定义方法
const loadJsonFromUrl = () => {
  try {
    const urlParams = new URLSearchParams(window.location.search)
    const encodedData = urlParams.get('data') // 获取 Base64 编码的数据
    if (encodedData) {
      try {
        // 1. Base64 解码
        const decodedStr = atob(encodedData.replace(/-/g, '+').replace(/_/g, '/'))
        // 2. 解析 JSON 字符串
        const receivedData = JSON.parse(decodedStr)
        // 3. 登录
        globalStore.loginWithoutCheck(receivedData.uuid,receivedData.userID, receivedData.userName)
        // 4. 重定向到首页
        router.push('/')
      } catch (error) {
        console.error('Failed to decode or parse data:', error)
      }
    } else {
      console.log('No data parameter found in URL')
    }
  } catch (error) {
    console.error('Failed to load data from URL:', error)
  }
}

// Add declaration at the top
let pollingInterval = null;

const checkLoginStart = async () => {
  console.log("checkLoginStart start");
  if (!globalStore.isLogin) {
    ifcheckLoginStart = false
    return
  }
  if(ifcheckLoginStart) return
      ifcheckLoginStart = true
  try {    
      pollingInterval = setInterval(async () => {
        const token = globalStore.TOKEN
        if (!token) {
          forceLogout()
          return
        }
        try {
          const res = await globalStore.checkLogin();
          console.log(res);

          if (!res.data.logged_in) {
            forceLogout()
          }
          // 如果登录状态正常，可选：更新用户信息
          // store.commit('SET_USER', res.data.user)
        } catch (error) {
          console.warn('登录状态检查失败，可能是网络问题或已登出')
          // 可判断状态码是否为 401
          if (error.response?.status === 401) {
            forceLogout()
          }
        }
      }, 5000) // 每 5 秒检查一次
    
  } catch (error) {
    throw error;
  }
}

// 使用 watch 监听变量变化
// 修正后的监听方式：
watch(() => globalStore.isLogin, (newVal) => {
  if(newVal) checkLoginStart()
})
// 生命周期：组件挂载后执行
onMounted(() => {
  loadJsonFromUrl()
  checkLoginStart()
})

// Add cleanup
import { onUnmounted } from 'vue';
onUnmounted(() => {
  if(pollingInterval) clearInterval(pollingInterval);
});
</script>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  height: 100%;
}
</style>
