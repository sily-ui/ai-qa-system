import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'
import { removeToken, setToken, getToken, getUserInfo, setUserInfo, isTokenExpired } from '@/utils/auth'

export const useUserStore = defineStore('user', () => {
  // 状态
  const user = ref(null)
  const token = ref(getToken())
  const loading = ref(false)
  const initialized = ref(false)

  // 计算属性
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userProfile = computed(() => user.value || {})

  // 初始化认证状态
  const initAuth = async () => {
    if (initialized.value) return // 避免重复初始化
    
    if (token.value) {
      // 检查token是否过期
       if (isTokenExpired()) {
         console.log('Token已过期，清除认证信息')
         logout(false) // 不显示退出消息
         initialized.value = true
         return
       }
      
      // 先尝试从localStorage恢复用户信息
      const savedUser = getUserInfo()
      if (savedUser) {
        user.value = savedUser
        initialized.value = true
        return
      }
      
      try {
        // 只有在没有用户信息时才请求API
        await getCurrentUser()
      } catch (error) {
        console.error('初始化认证失败:', error)
        logout()
      }
    }
    
    initialized.value = true
  }

  // 登录
  const login = async (credentials) => {
    loading.value = true
    try {
      // 第一步：获取访问令牌
      const response = await api.post('/auth/login/json', credentials)
      const { access_token } = response.data
      
      token.value = access_token
      setToken(access_token)
      
      // 第二步：获取用户信息
      try {
        await getCurrentUser()
      } catch (userError) {
        // 如果获取用户信息失败，清除token
        token.value = null
        removeToken()
        const message = userError.response?.data?.detail || '获取用户信息失败'
        ElMessage.error(message)
        return { success: false, message }
      }
      
      ElMessage.success('登录成功')
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '登录失败'
      ElMessage.error(message)
      return { success: false, message }
    } finally {
      loading.value = false
    }
  }

  // 注册
  const register = async (userData) => {
    loading.value = true
    try {
      const response = await api.post('/auth/register', userData)
      ElMessage.success('注册成功，请登录')
      return { success: true, data: response.data }
    } catch (error) {
      const message = error.response?.data?.detail || '注册失败'
      ElMessage.error(message)
      return { success: false, message }
    } finally {
      loading.value = false
    }
  }

  // 获取当前用户信息
  const getCurrentUser = async () => {
    try {
      const response = await api.get('/auth/me')
      user.value = response.data
      setUserInfo(response.data) // 保存到localStorage
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      throw error
    }
  }

  // 更新用户资料
  const updateProfile = async (profileData) => {
    loading.value = true
    try {
      const response = await api.put('/users/profile', profileData)
      user.value = { ...user.value, ...response.data }
      ElMessage.success('资料更新成功')
      return { success: true, data: response.data }
    } catch (error) {
      const message = error.response?.data?.detail || '更新失败'
      ElMessage.error(message)
      return { success: false, message }
    } finally {
      loading.value = false
    }
  }

  // 修改密码
  const changePassword = async (passwordData) => {
    loading.value = true
    try {
      await api.put('/users/password', passwordData)
      ElMessage.success('密码修改成功')
      return { success: true }
    } catch (error) {
      const message = error.response?.data?.detail || '密码修改失败'
      ElMessage.error(message)
      return { success: false, message }
    } finally {
      loading.value = false
    }
  }

  // 登出
  const logout = (showMessage = true) => {
    user.value = null
    token.value = null
    initialized.value = false
    removeToken() // 这个方法已经会清除localStorage中的用户信息
    if (showMessage) {
      ElMessage.success('已退出登录')
    }
  }

  // 刷新令牌
  const refreshToken = async () => {
    try {
      const response = await api.post('/auth/refresh')
      const { access_token } = response.data
      token.value = access_token
      setToken(access_token)
      return access_token
    } catch (error) {
      console.error('刷新令牌失败:', error)
      logout()
      throw error
    }
  }

  return {
    // 状态
    user,
    token,
    loading,
    initialized,
    
    // 计算属性
    isAuthenticated,
    userProfile,
    
    // 方法
    initAuth,
    login,
    register,
    getCurrentUser,
    updateProfile,
    changePassword,
    logout,
    refreshToken
  }
})