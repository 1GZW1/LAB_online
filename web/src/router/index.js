import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import BlankLayout from '@/layouts/BlankLayout.vue'
import { useUserStore } from '@/stores/user'
import ExperimentExecutionTypeB from '@/views/ExperimentExecutionTypeB.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'main',
      component: BlankLayout,
      children: [
        {
          path: '',
          name: 'Home',
          component: () => import('../views/HomeView.vue'),
          meta: { keepAlive: true, requiresAuth: false }
        }
      ]
    },
    // 登录页保留但不再导航使用
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { requiresAuth: false }
    },

    {
      path: '/chat',
      name: 'chat',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'ChatComp',
          component: () => import('../views/ChatView.vue'),
          meta: { keepAlive: true, requiresAuth: true, requiresAdmin: false }
        }
      ]
    },
    {
      path: '/agent',
      name: 'AgentMain',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'AgentComp',
          component: () => import('../views/AgentView.vue'),
          meta: { keepAlive: true, requiresAuth: true, requiresAdmin: true }
        }
      ]
    },
    {
      path: '/agent/:agent_id',
      name: 'AgentSinglePage',
      component: () => import('../views/AgentSingleView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/test-step5',
      name: 'TestStep5',
      component: () => import('../views/TestStep5.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/test-step5-simple',
      name: 'TestStep5Simple',
      component: () => import('../views/TestStep5Simple.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/test-step4-to-step5',
      name: 'TestStep4ToStep5',
      component: () => import('../views/TestStep4ToStep5.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/test-display-mode',
      name: 'TestDisplayMode',
      component: () => import('../views/TestDisplayMode.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/graph',
      name: 'graph',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'GraphComp',
          component: () => import('../views/GraphView.vue'),
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: true }
        }
      ]
    },
    {
      path: '/kg-demo',
      name: 'kg-demo',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'StagedKnowledgeGraph',
          component: () => import('../views/StagedKnowledgeGraphView.vue'),
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: false }
        }
      ]
    },
    {
      path: '/experiment',
      name: 'experiment',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'ExperimentListComp',
          component: () => import('../views/ExperimentListView.vue'),
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: false }
        },
        {
          path: ':id',
          name: 'ExperimentDetail',
          component: () => import('../views/ExperimentDetail.vue'),
          props: true, // 启用props传参
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: false }
        },
        {
          path: ':id/run', // 路径包含实验 ID
          name: 'ExperimentExecution', // 给路由命名，方便跳转
          component: () => import('../views/ExperimentExecution.vue'),
          props: true, // 启用props传参映射到新的组件
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: false }
        },
        {
          path: '/experiment/typeb/execute/:id',
          name: 'ExperimentExecutionTypeB',
          component: ExperimentExecutionTypeB
        }
      ]
    },
    {
      path: '/database',
      name: 'database',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'DatabaseComp',
          component: () => import('../views/DataBaseView.vue'),
          meta: { keepAlive: true, requiresAuth: true, requiresAdmin: true }
        },
        {
          path: ':database_id',
          name: 'DatabaseInfoComp',
          component: () => import('../views/DataBaseInfoView.vue'),
          meta: { keepAlive: false, requiresAuth: true, requiresAdmin: true }
        }
      ]
    },
    {
      path: '/setting',
      name: 'setting',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'SettingComp',
          component: () => import('../views/SettingView.vue'),
          meta: { keepAlive: true, requiresAuth: true, requiresAdmin: true }
        }
      ]
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('../views/EmptyView.vue'),
      meta: { requiresAuth: false }
    }
  ]
})

// 全局前置守卫
router.beforeEach(async (to, from, next) => {
  // 检查路由是否需要认证
  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth === true)
  const requiresAdmin = to.matched.some((record) => record.meta.requiresAdmin)

  const userStore = useUserStore()
  const isLoggedIn = userStore.isLoggedIn
  const isAdmin = userStore.isAdmin

  // 如果路由需要认证但用户未登录
  if (requiresAuth && !isLoggedIn) {
    // 阻止进入受保护页面，回到首页，不显示登录页
    next('/')
    return
  }

  // 如果路由需要管理员权限但用户不是管理员
  if (requiresAdmin && !isAdmin) {
    // 如果是普通用户，跳转到默认智能体页面
    try {
      // 先尝试获取默认智能体
      const response = await fetch('/api/chat/default_agent')
      if (response.ok) {
        const data = await response.json()
        if (data.default_agent_id) {
          // 如果存在默认智能体，直接跳转
          next(`/agent/${data.default_agent_id}`)
          return
        }
      }

      // 如果没有默认智能体，则获取第一个可用智能体
      const agentResponse = await fetch('/api/chat/agent')
      if (agentResponse.ok) {
        const agentData = await agentResponse.json()
        if (agentData.agents && agentData.agents.length > 0) {
          const firstAgentId = agentData.agents[0].name
          next(`/agent/${firstAgentId}`)
        } else {
          next('/')
        }
      } else {
        next('/')
      }
    } catch (error) {
      console.error('获取智能体信息失败:', error)
      next('/')
    }
    return
  }

  // 如果用户已登录但访问登录页
  // 不再使用登录页。若访问则回首页
  if (to.path === '/login') {
    next('/')
    return
  }

  // 其他情况正常导航
  next()
})

export default router
