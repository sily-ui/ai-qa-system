import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  // 状态
  const isDark = ref(false)
  const sidebarCollapsed = ref(false)

  // 初始化主题
  const initTheme = () => {
    // 从本地存储获取主题设置
    const savedTheme = localStorage.getItem('theme')
    const savedSidebar = localStorage.getItem('sidebarCollapsed')
    
    if (savedTheme) {
      isDark.value = savedTheme === 'dark'
    } else {
      // 检测系统主题偏好
      isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches
    }
    
    if (savedSidebar) {
      sidebarCollapsed.value = savedSidebar === 'true'
    }
    
    applyTheme()
  }

  // 切换主题
  const toggleTheme = () => {
    isDark.value = !isDark.value
    applyTheme()
    localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
  }

  // 应用主题
  const applyTheme = () => {
    const html = document.documentElement
    if (isDark.value) {
      html.classList.add('dark')
    } else {
      html.classList.remove('dark')
    }
  }

  // 切换侧边栏
  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
    localStorage.setItem('sidebarCollapsed', sidebarCollapsed.value.toString())
  }

  // 设置侧边栏状态
  const setSidebarCollapsed = (collapsed) => {
    sidebarCollapsed.value = collapsed
    localStorage.setItem('sidebarCollapsed', collapsed.toString())
  }

  return {
    // 状态
    isDark,
    sidebarCollapsed,
    
    // 方法
    initTheme,
    toggleTheme,
    toggleSidebar,
    setSidebarCollapsed
  }
})