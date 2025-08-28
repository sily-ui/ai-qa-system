// Token存储键名
const TOKEN_KEY = 'access_token'
const USER_KEY = 'user_info'

// 获取token
export const getToken = () => {
  return localStorage.getItem(TOKEN_KEY)
}

// 设置token
export const setToken = (token) => {
  localStorage.setItem(TOKEN_KEY, token)
}

// 移除token
export const removeToken = () => {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}

// 获取用户信息
export const getUserInfo = () => {
  const userInfo = localStorage.getItem(USER_KEY)
  return userInfo ? JSON.parse(userInfo) : null
}

// 设置用户信息
export const setUserInfo = (userInfo) => {
  localStorage.setItem(USER_KEY, JSON.stringify(userInfo))
}

// 检查token是否存在
export const hasToken = () => {
  return !!getToken()
}

// 检查token是否过期（简单检查）
export const isTokenExpired = () => {
  const token = getToken()
  if (!token) return true
  
  try {
    // 解析JWT token的payload部分
    const payload = JSON.parse(atob(token.split('.')[1]))
    const currentTime = Math.floor(Date.now() / 1000)
    
    // 检查是否过期
    return payload.exp < currentTime
  } catch (error) {
    console.error('解析token失败:', error)
    return true
  }
}

// 清除所有认证信息
export const clearAuth = () => {
  removeToken()
}

// 格式化用户显示名称
export const formatUserName = (user) => {
  if (!user) return '未知用户'
  return user.full_name || user.username || user.email || '未知用户'
}

// 获取用户头像URL
export const getUserAvatar = (user) => {
  if (!user) return null
  
  if (user.avatar_url) {
    // 如果是相对路径，添加基础URL
    if (user.avatar_url.startsWith('/')) {
      return `${window.location.origin}${user.avatar_url}`
    }
    return user.avatar_url
  }
  
  // 生成默认头像（使用用户名首字母）
  const name = formatUserName(user)
  const firstLetter = name.charAt(0).toUpperCase()
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(firstLetter)}&background=409eff&color=fff&size=40`
}