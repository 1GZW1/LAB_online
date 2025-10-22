import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import store from "./stores";
import Antd from 'ant-design-vue'

import 'ant-design-vue/dist/reset.css'
import './assets/main.css'
import { createVuestic } from 'vuestic-ui'
import 'vuestic-ui/css'
import "./assets/scss/argon-dashboard.scss";

import "./assets/css/nucleo-icons.css";

// 引入 Element Plus 支援分階段圖譜頁面
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'


const app = createApp(App)
app.use(createVuestic())
app.use(createPinia())
app.use(router)
app.use(store)
app.use(Antd)
app.use(ElementPlus)

app.mount('#app')
