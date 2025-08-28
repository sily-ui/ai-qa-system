<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <div class="university-logo">
          <svg viewBox="0 0 100 100" class="logo-icon">
            <circle cx="50" cy="50" r="45" fill="#1e40af" stroke="#3b82f6" stroke-width="2"/>
            <path d="M30 45 L50 35 L70 45 L70 65 L50 75 L30 65 Z" fill="#ffffff"/>
            <rect x="48" y="40" width="4" height="25" fill="#1e40af"/>
            <rect x="35" y="50" width="30" height="3" fill="#1e40af"/>
          </svg>
        </div>
        <h1 class="login-title">智慧校园AI问答系统</h1>
        <p class="login-subtitle">连接知识，启发未来 · 欢迎登录</p>
      </div>
      
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        class="login-form"
        @submit.prevent="handleLogin"
      >
        <el-form-item prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="用户名或邮箱"
            size="large"
            :prefix-icon="User"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="密码"
            size="large"
            :prefix-icon="Lock"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        
        <el-form-item>
          <div class="login-options">
            <el-checkbox v-model="loginForm.remember">记住我</el-checkbox>
            <el-link type="primary" :underline="false">忘记密码？</el-link>
          </div>
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="login-button"
            :loading="userStore.loading"
            @click="handleLogin"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="login-footer">
        <span>还没有账户？</span>
        <el-link type="primary" :underline="false" @click="$router.push('/register')">
          立即注册
        </el-link>
      </div>
    </div>
    
    <!-- 背景装饰 -->
    <div class="login-bg">
      <div class="bg-shape shape-1"></div>
      <div class="bg-shape shape-2"></div>
      <div class="bg-shape shape-3"></div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const loginFormRef = ref()

// 表单数据
const loginForm = reactive({
  username: '',
  password: '',
  remember: false
})

// 表单验证规则
const loginRules = {
  username: [
    { required: true, message: '请输入用户名或邮箱', trigger: 'blur' },
    { min: 3, message: '用户名至少3个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ]
}

// 处理登录
const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  try {
    const valid = await loginFormRef.value.validate()
    if (!valid) return
    
    const result = await userStore.login({
      username: loginForm.username,
      password: loginForm.password
    })
    
    if (result.success) {
      // 登录成功，等待状态更新后跳转
      const redirect = route.query.redirect || '/chat'
      console.log('登录成功，准备跳转到:', redirect)
      
      // 等待一小段时间确保状态完全更新
      await new Promise(resolve => setTimeout(resolve, 100))
      
      console.log('当前认证状态:', userStore.isAuthenticated)
      console.log('用户信息:', userStore.user)
      
      await router.push(redirect)
      console.log('跳转完成')
    } else {
      console.error('登录失败:', result.message)
    }
  } catch (error) {
    console.error('登录异常:', error)
  }
}

// 页面加载时的处理
onMounted(() => {
  // 如果已经登录，直接跳转
  if (userStore.isAuthenticated) {
    router.push('/chat')
  }
})
</script>

<style lang="scss" scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 25%, #60a5fa 50%, #93c5fd 75%, #dbeafe 100%);
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
      radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 40% 40%, rgba(59, 130, 246, 0.1) 0%, transparent 50%);
    z-index: 1;
  }
}

.login-card {
  width: 420px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  padding: 48px 40px;
  box-shadow: 
    0 25px 50px rgba(30, 64, 175, 0.15),
    0 0 0 1px rgba(59, 130, 246, 0.1);
  backdrop-filter: blur(20px);
  position: relative;
  z-index: 2;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.university-logo {
  margin-bottom: 24px;
  display: flex;
  justify-content: center;
}

.logo-icon {
  width: 80px;
  height: 80px;
  filter: drop-shadow(0 4px 8px rgba(30, 64, 175, 0.2));
  animation: logoFloat 3s ease-in-out infinite;
}

@keyframes logoFloat {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-5px); }
}

.login-title {
  font-size: 26px;
  font-weight: 700;
  background: linear-gradient(135deg, #1e40af, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 12px;
  letter-spacing: -0.5px;
}

.login-subtitle {
  color: #64748b;
  font-size: 15px;
  font-weight: 500;
  line-height: 1.5;
}

.login-form {
  .el-form-item {
    margin-bottom: 28px;
  }
  
  :deep(.el-input__wrapper) {
    border-radius: 12px;
    border: 2px solid #e2e8f0;
    box-shadow: none;
    transition: all 0.3s ease;
    
    &:hover {
      border-color: #3b82f6;
    }
    
    &.is-focus {
      border-color: #1e40af;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
  }
  
  :deep(.el-input__inner) {
    font-weight: 500;
    color: #1e293b;
  }
}

.login-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  
  :deep(.el-checkbox__label) {
    color: #64748b;
    font-weight: 500;
  }
  
  :deep(.el-link) {
    color: #3b82f6;
    font-weight: 600;
    
    &:hover {
      color: #1e40af;
    }
  }
}

.login-button {
  width: 100%;
  height: 52px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
  border: none;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(30, 64, 175, 0.3);
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(30, 64, 175, 0.4);
  }
  
  &:active {
    transform: translateY(0);
  }
}

.login-footer {
  text-align: center;
  margin-top: 32px;
  color: #64748b;
  font-size: 15px;
  font-weight: 500;
  
  .el-link {
    margin-left: 8px;
    color: #3b82f6;
    font-weight: 600;
    
    &:hover {
      color: #1e40af;
    }
  }
}

// 背景装饰
.login-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

.bg-shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  animation: float 8s ease-in-out infinite;
  
  &.shape-1 {
    width: 300px;
    height: 300px;
    top: 5%;
    left: 5%;
    background: radial-gradient(circle, rgba(59, 130, 246, 0.1) 0%, rgba(147, 197, 253, 0.05) 70%, transparent 100%);
    animation-delay: 0s;
  }
  
  &.shape-2 {
    width: 200px;
    height: 200px;
    top: 50%;
    right: 8%;
    background: radial-gradient(circle, rgba(30, 64, 175, 0.08) 0%, rgba(96, 165, 250, 0.04) 70%, transparent 100%);
    animation-delay: 3s;
  }
  
  &.shape-3 {
    width: 150px;
    height: 150px;
    bottom: 15%;
    left: 15%;
    background: radial-gradient(circle, rgba(147, 197, 253, 0.1) 0%, rgba(219, 234, 254, 0.05) 70%, transparent 100%);
    animation-delay: 6s;
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg) scale(1);
  }
  33% {
    transform: translateY(-15px) rotate(120deg) scale(1.05);
  }
  66% {
    transform: translateY(-10px) rotate(240deg) scale(0.95);
  }
}

// 响应式设计
@media (max-width: 480px) {
  .login-card {
    width: 90%;
    padding: 24px;
    margin: 20px;
  }
  
  .login-title {
    font-size: 24px;
  }
}

// 暗色主题适配
:root.dark {
  .login-container {
    background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  }
  
  .login-card {
    background: var(--el-bg-color-overlay);
    border: 1px solid var(--el-border-color);
  }
}
</style>