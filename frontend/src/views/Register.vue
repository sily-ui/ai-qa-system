<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <h1 class="register-title">创建账户</h1>
        <p class="register-subtitle">加入AI问答系统，开始智能对话</p>
      </div>
      
      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        class="register-form"
        @submit.prevent="handleRegister"
      >
        <el-form-item prop="username">
          <el-input
            v-model="registerForm.username"
            placeholder="用户名"
            size="large"
            :prefix-icon="User"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="email">
          <el-input
            v-model="registerForm.email"
            placeholder="邮箱地址"
            size="large"
            :prefix-icon="Message"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="full_name">
          <el-input
            v-model="registerForm.full_name"
            placeholder="真实姓名（可选）"
            size="large"
            :prefix-icon="UserFilled"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="密码"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        
        <el-form-item prop="confirmPassword">
          <el-input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="确认密码"
            size="large"
            :prefix-icon="Lock"
            show-password
            @keyup.enter="handleRegister"
          />
        </el-form-item>
        
        <!-- 密码强度指示器 -->
        <div v-if="registerForm.password" class="password-strength">
          <div class="strength-label">密码强度：</div>
          <div class="strength-bar">
            <div 
              class="strength-fill" 
              :class="passwordStrength.level"
              :style="{ width: passwordStrength.percentage + '%' }"
            ></div>
          </div>
          <div class="strength-text" :class="passwordStrength.level">
            {{ passwordStrength.text }}
          </div>
        </div>
        
        <el-form-item prop="agreement">
          <el-checkbox v-model="registerForm.agreement">
            我已阅读并同意
            <el-link type="primary" :underline="false">《用户协议》</el-link>
            和
            <el-link type="primary" :underline="false">《隐私政策》</el-link>
          </el-checkbox>
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="register-button"
            :loading="userStore.loading"
            @click="handleRegister"
          >
            注册账户
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="register-footer">
        <span>已有账户？</span>
        <el-link type="primary" :underline="false" @click="$router.push('/login')">
          立即登录
        </el-link>
      </div>
    </div>
    
    <!-- 背景装饰 -->
    <div class="register-bg">
      <div class="bg-shape shape-1"></div>
      <div class="bg-shape shape-2"></div>
      <div class="bg-shape shape-3"></div>
      <div class="bg-shape shape-4"></div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { User, UserFilled, Lock, Message } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { isValidEmail, isValidUsername, validatePassword } from '@/utils'

const router = useRouter()
const userStore = useUserStore()
const registerFormRef = ref()

// 表单数据
const registerForm = reactive({
  username: '',
  email: '',
  full_name: '',
  password: '',
  confirmPassword: '',
  agreement: false
})

// 密码强度计算
const passwordStrength = computed(() => {
  const password = registerForm.password
  if (!password) return { level: 'weak', percentage: 0, text: '' }
  
  const validation = validatePassword(password)
  const score = Math.max(0, 4 - validation.errors.length)
  
  const levels = {
    0: { level: 'weak', percentage: 25, text: '弱' },
    1: { level: 'weak', percentage: 25, text: '弱' },
    2: { level: 'medium', percentage: 50, text: '中等' },
    3: { level: 'strong', percentage: 75, text: '强' },
    4: { level: 'very-strong', percentage: 100, text: '很强' }
  }
  
  return levels[score]
})

// 自定义验证器
const validateUsername = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入用户名'))
  } else if (!isValidUsername(value)) {
    callback(new Error('用户名只能包含字母、数字、下划线，长度3-20位'))
  } else {
    callback()
  }
}

const validateEmail = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入邮箱地址'))
  } else if (!isValidEmail(value)) {
    callback(new Error('请输入有效的邮箱地址'))
  } else {
    callback()
  }
}

const validatePasswordStrength = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入密码'))
  } else {
    const validation = validatePassword(value)
    if (!validation.isValid) {
      callback(new Error(validation.errors[0]))
    } else {
      // 验证确认密码
      if (registerForm.confirmPassword) {
        registerFormRef.value.validateField('confirmPassword')
      }
      callback()
    }
  }
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请确认密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validateAgreement = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请阅读并同意用户协议和隐私政策'))
  } else {
    callback()
  }
}

// 表单验证规则
const registerRules = {
  username: [{ validator: validateUsername, trigger: 'blur' }],
  email: [{ validator: validateEmail, trigger: 'blur' }],
  password: [{ validator: validatePasswordStrength, trigger: 'blur' }],
  confirmPassword: [{ validator: validateConfirmPassword, trigger: 'blur' }],
  agreement: [{ validator: validateAgreement, trigger: 'change' }]
}

// 处理注册
const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  try {
    const valid = await registerFormRef.value.validate()
    if (!valid) return
    
    const result = await userStore.register({
      username: registerForm.username,
      email: registerForm.email,
      full_name: registerForm.full_name || undefined,
      password: registerForm.password
    })
    
    if (result.success) {
      // 注册成功，跳转到登录页
      router.push('/login')
    }
  } catch (error) {
    console.error('注册失败:', error)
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
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
  padding: 20px 0;
}

.register-card {
  width: 450px;
  background: var(--el-bg-color);
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  position: relative;
  z-index: 2;
  max-height: 90vh;
  overflow-y: auto;
}

.register-header {
  text-align: center;
  margin-bottom: 32px;
}

.register-title {
  font-size: 28px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  margin-bottom: 8px;
}

.register-subtitle {
  color: var(--el-text-color-secondary);
  font-size: 14px;
}

.register-form {
  .el-form-item {
    margin-bottom: 20px;
  }
}

.password-strength {
  margin-bottom: 16px;
  font-size: 12px;
  
  .strength-label {
    color: var(--el-text-color-secondary);
    margin-bottom: 4px;
  }
  
  .strength-bar {
    height: 4px;
    background: var(--el-border-color-lighter);
    border-radius: 2px;
    overflow: hidden;
    margin-bottom: 4px;
    
    .strength-fill {
      height: 100%;
      transition: all 0.3s ease;
      
      &.weak {
        background: var(--el-color-danger);
      }
      
      &.medium {
        background: var(--el-color-warning);
      }
      
      &.strong {
        background: var(--el-color-success);
      }
      
      &.very-strong {
        background: linear-gradient(90deg, var(--el-color-success), #52c41a);
      }
    }
  }
  
  .strength-text {
    text-align: right;
    
    &.weak {
      color: var(--el-color-danger);
    }
    
    &.medium {
      color: var(--el-color-warning);
    }
    
    &.strong,
    &.very-strong {
      color: var(--el-color-success);
    }
  }
}

.register-button {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 500;
}

.register-footer {
  text-align: center;
  margin-top: 24px;
  color: var(--el-text-color-secondary);
  font-size: 14px;
  
  .el-link {
    margin-left: 8px;
  }
}

// 背景装饰
.register-bg {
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
  background: rgba(255, 255, 255, 0.1);
  animation: float 8s ease-in-out infinite;
  
  &.shape-1 {
    width: 180px;
    height: 180px;
    top: 5%;
    left: 5%;
    animation-delay: 0s;
  }
  
  &.shape-2 {
    width: 120px;
    height: 120px;
    top: 20%;
    right: 10%;
    animation-delay: 2s;
  }
  
  &.shape-3 {
    width: 200px;
    height: 200px;
    bottom: 10%;
    left: 15%;
    animation-delay: 4s;
  }
  
  &.shape-4 {
    width: 80px;
    height: 80px;
    bottom: 30%;
    right: 20%;
    animation-delay: 6s;
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  33% {
    transform: translateY(-15px) rotate(120deg);
  }
  66% {
    transform: translateY(-10px) rotate(240deg);
  }
}

// 响应式设计
@media (max-width: 480px) {
  .register-card {
    width: 90%;
    padding: 24px;
    margin: 20px;
  }
  
  .register-title {
    font-size: 24px;
  }
}

// 暗色主题适配
:root.dark {
  .register-container {
    background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  }
  
  .register-card {
    background: var(--el-bg-color-overlay);
    border: 1px solid var(--el-border-color);
  }
}
</style>