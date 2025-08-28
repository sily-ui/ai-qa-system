<template>
  <div class="profile-container">
    <div class="profile-header">
      <el-button
        :icon="ArrowLeft"
        circle
        @click="$router.back()"
        class="back-btn"
      />
      <h1 class="page-title">个人资料</h1>
      <div class="header-actions">
        <el-button
          :icon="themeStore.isDark ? Sunny : Moon"
          circle
          @click="themeStore.toggleTheme"
        />
      </div>
    </div>
    
    <div class="profile-content">
      <!-- 用户信息卡片 -->
      <el-card class="user-info-card">
        <template #header>
          <div class="card-header">
            <span>基本信息</span>
            <el-button
              v-if="!editMode"
              :icon="Edit"
              size="small"
              @click="enterEditMode"
            >
              编辑
            </el-button>
            <div v-else class="edit-actions">
              <el-button size="small" @click="cancelEdit">取消</el-button>
              <el-button
                type="primary"
                size="small"
                :loading="updating"
                @click="saveProfile"
              >
                保存
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="user-info">
          <!-- 头像 -->
          <div class="avatar-section">
            <el-upload
              :action="uploadAction"
              :headers="uploadHeaders"
              :before-upload="beforeAvatarUpload"
              :on-success="onAvatarSuccess"
              :on-error="onAvatarError"
              :show-file-list="false"
              accept="image/*"
              class="avatar-upload"
            >
              <el-avatar
                :src="profileForm.avatar || getUserAvatar(userStore.user)"
                :size="80"
                class="user-avatar"
              >
                {{ formatUserName(userStore.user).charAt(0) }}
              </el-avatar>
              <div v-if="editMode" class="avatar-overlay">
                <el-icon><Camera /></el-icon>
                <span>更换头像</span>
              </div>
            </el-upload>
          </div>
          
          <!-- 用户信息表单 -->
          <div class="info-form">
            <el-form
              ref="profileFormRef"
              :model="profileForm"
              :rules="profileRules"
              label-width="80px"
              :disabled="!editMode"
            >
              <el-form-item label="用户名" prop="username">
                <el-input
                  v-model="profileForm.username"
                  placeholder="请输入用户名"
                  :readonly="!editMode"
                />
              </el-form-item>
              
              <el-form-item label="邮箱" prop="email">
                <el-input
                  v-model="profileForm.email"
                  placeholder="请输入邮箱"
                  :readonly="!editMode"
                />
              </el-form-item>
              
              <el-form-item label="真实姓名" prop="real_name">
                <el-input
                  v-model="profileForm.real_name"
                  placeholder="请输入真实姓名"
                  :readonly="!editMode"
                />
              </el-form-item>
              
              <el-form-item label="个人简介">
                <el-input
                  v-model="profileForm.bio"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入个人简介"
                  :readonly="!editMode"
                  maxlength="200"
                  show-word-limit
                />
              </el-form-item>
            </el-form>
          </div>
        </div>
      </el-card>
      
      <!-- 账户安全 -->
      <el-card class="security-card">
        <template #header>
          <span>账户安全</span>
        </template>
        
        <div class="security-items">
          <div class="security-item">
            <div class="item-info">
              <div class="item-title">登录密码</div>
              <div class="item-desc">定期更换密码可以提高账户安全性</div>
            </div>
            <el-button @click="showChangePassword = true">修改密码</el-button>
          </div>
          
          <div class="security-item">
            <div class="item-info">
              <div class="item-title">注册时间</div>
              <div class="item-desc">{{ formatTime(userStore.user?.created_at) }}</div>
            </div>
          </div>
          
          <div class="security-item">
            <div class="item-info">
              <div class="item-title">最后登录</div>
              <div class="item-desc">{{ formatTime(userStore.user?.last_login) }}</div>
            </div>
          </div>
        </div>
      </el-card>
      
      <!-- 应用设置 -->
      <el-card class="settings-card">
        <template #header>
          <span>应用设置</span>
        </template>
        
        <div class="settings-items">
          <div class="setting-item">
            <div class="item-info">
              <div class="item-title">深色模式</div>
              <div class="item-desc">切换应用主题</div>
            </div>
            <el-switch
              v-model="themeStore.isDark"
              @change="themeStore.toggleTheme"
            />
          </div>
          
          <div class="setting-item">
            <div class="item-info">
              <div class="item-title">消息通知</div>
              <div class="item-desc">接收新消息通知</div>
            </div>
            <el-switch v-model="settings.notifications" />
          </div>
          
          <div class="setting-item">
            <div class="item-info">
              <div class="item-title">自动保存对话</div>
              <div class="item-desc">自动保存对话历史</div>
            </div>
            <el-switch v-model="settings.autoSave" />
          </div>
        </div>
      </el-card>
      
      <!-- 危险操作 -->
      <el-card class="danger-card">
        <template #header>
          <span>危险操作</span>
        </template>
        
        <div class="danger-items">
          <div class="danger-item">
            <div class="item-info">
              <div class="item-title">清空所有对话</div>
              <div class="item-desc">删除所有对话记录，此操作不可恢复</div>
            </div>
            <el-button type="danger" @click="clearAllConversations">
              清空对话
            </el-button>
          </div>
          
          <div class="danger-item">
            <div class="item-info">
              <div class="item-title">注销账户</div>
              <div class="item-desc">永久删除账户和所有数据，此操作不可恢复</div>
            </div>
            <el-button type="danger" @click="deleteAccount">
              注销账户
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
    
    <!-- 修改密码对话框 -->
    <el-dialog
      v-model="showChangePassword"
      title="修改密码"
      width="400px"
      :before-close="handlePasswordDialogClose"
    >
      <el-form
        ref="passwordFormRef"
        :model="passwordForm"
        :rules="passwordRules"
        label-width="100px"
        @submit.prevent="changePassword"
      >
        <el-form-item label="当前密码" prop="currentPassword">
          <el-input
            v-model="passwordForm.currentPassword"
            type="password"
            placeholder="请输入当前密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            placeholder="请输入新密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            placeholder="请再次输入新密码"
            show-password
            @keyup.enter="changePassword"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="handlePasswordDialogClose">取消</el-button>
        <el-button
          type="primary"
          :loading="changingPassword"
          @click="changePassword"
        >
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowLeft, Sunny, Moon, Edit, Camera
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useChatStore } from '@/stores/chat'
import { useThemeStore } from '@/stores/theme'
import { formatUserName, getUserAvatar, getToken } from '@/utils/auth'
import { formatTime as formatTimeUtil, isImageFile } from '@/utils'
import { isValidEmail, validatePassword } from '@/utils'

const router = useRouter()
const userStore = useUserStore()
const chatStore = useChatStore()
const themeStore = useThemeStore()

// 表单引用
const profileFormRef = ref()
const passwordFormRef = ref()

// 编辑状态
const editMode = ref(false)
const updating = ref(false)

// 个人资料表单
const profileForm = reactive({
  username: '',
  email: '',
  real_name: '',
  bio: '',
  avatar: ''
})

// 原始数据备份
const originalData = reactive({})

// 表单验证规则
const profileRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { 
      validator: (rule, value, callback) => {
        if (value && !isValidEmail(value)) {
          callback(new Error('请输入有效的邮箱地址'))
        } else {
          callback()
        }
      }, 
      trigger: 'blur' 
    }
  ],
  real_name: [
    { max: 50, message: '真实姓名不能超过50个字符', trigger: 'blur' }
  ]
}

// 密码修改
const showChangePassword = ref(false)
const changingPassword = ref(false)
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const passwordRules = {
  currentPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { 
      validator: (rule, value, callback) => {
        const result = validatePassword(value)
        if (!result.isValid) {
          callback(new Error(result.errors[0]))
        } else {
          callback()
        }
      }, 
      trigger: 'blur' 
    }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 应用设置
const settings = reactive({
  notifications: true,
  autoSave: true
})

// 头像上传
const uploadAction = '/upload/image'
const uploadHeaders = computed(() => ({
  'Authorization': `Bearer ${getToken()}`
}))

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return '未知'
  return formatTimeUtil(timestamp)
}

// 初始化数据
const initData = () => {
  const user = userStore.user
  if (user) {
    Object.assign(profileForm, {
      username: user.username || '',
      email: user.email || '',
      real_name: user.real_name || '',
      bio: user.bio || '',
      avatar: user.avatar || ''
    })
    
    // 备份原始数据
    Object.assign(originalData, { ...profileForm })
  }
}

// 进入编辑模式
const enterEditMode = () => {
  editMode.value = true
  Object.assign(originalData, { ...profileForm })
}

// 取消编辑
const cancelEdit = () => {
  editMode.value = false
  Object.assign(profileForm, { ...originalData })
}

// 保存个人资料
const saveProfile = async () => {
  try {
    await profileFormRef.value?.validate()
    
    updating.value = true
    
    await userStore.updateProfile({
      username: profileForm.username,
      email: profileForm.email,
      real_name: profileForm.real_name,
      bio: profileForm.bio,
      avatar: profileForm.avatar
    })
    
    editMode.value = false
    Object.assign(originalData, { ...profileForm })
    
    ElMessage.success('个人资料更新成功')
  } catch (error) {
    console.error('更新个人资料失败:', error)
  } finally {
    updating.value = false
  }
}

// 头像上传前检查
const beforeAvatarUpload = (file) => {
  if (!isImageFile(file.name)) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  
  const maxSize = 2 * 1024 * 1024 // 2MB
  if (file.size > maxSize) {
    ElMessage.error('图片大小不能超过 2MB')
    return false
  }
  
  return true
}

// 头像上传成功
const onAvatarSuccess = (response) => {
  if (response.code === 200) {
    profileForm.avatar = response.data.url
    ElMessage.success('头像上传成功')
  } else {
    ElMessage.error(response.message || '头像上传失败')
  }
}

// 头像上传失败
const onAvatarError = (error) => {
  console.error('头像上传失败:', error)
  ElMessage.error('头像上传失败')
}

// 修改密码
const changePassword = async () => {
  try {
    await passwordFormRef.value?.validate()
    
    changingPassword.value = true
    
    await userStore.changePassword({
      current_password: passwordForm.currentPassword,
      new_password: passwordForm.newPassword
    })
    
    showChangePassword.value = false
    resetPasswordForm()
    
    ElMessage.success('密码修改成功')
  } catch (error) {
    console.error('修改密码失败:', error)
  } finally {
    changingPassword.value = false
  }
}

// 重置密码表单
const resetPasswordForm = () => {
  Object.assign(passwordForm, {
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  })
  passwordFormRef.value?.clearValidate()
}

// 处理密码对话框关闭
const handlePasswordDialogClose = () => {
  showChangePassword.value = false
  resetPasswordForm()
}

// 清空所有对话
const clearAllConversations = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有对话吗？此操作不可恢复。',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 调用清空对话的API
    await chatStore.clearAllConversations()
    
    ElMessage.success('所有对话已清空')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清空对话失败:', error)
    }
  }
}

// 注销账户
const deleteAccount = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要注销账户吗？此操作将永久删除您的账户和所有数据，且不可恢复。',
      '确认注销',
      {
        confirmButtonText: '确定注销',
        cancelButtonText: '取消',
        type: 'error'
      }
    )
    
    // 二次确认
    await ElMessageBox.prompt(
      '请输入您的用户名以确认注销操作',
      '确认注销',
      {
        confirmButtonText: '确定注销',
        cancelButtonText: '取消',
        inputPattern: new RegExp(`^${userStore.user?.username}$`),
        inputErrorMessage: '用户名不匹配'
      }
    )
    
    // 调用注销账户的API
    await userStore.deleteAccount()
    
    ElMessage.success('账户已注销')
    router.push('/login')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('注销账户失败:', error)
    }
  }
}

// 组件挂载时初始化数据
onMounted(() => {
  initData()
})
</script>

<style lang="scss" scoped>
.profile-container {
  min-height: 100vh;
  background: var(--el-bg-color-page);
}

.profile-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $spacing-lg;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);
  
  .page-title {
    font-size: 20px;
    font-weight: 600;
    color: var(--el-text-color-primary);
    margin: 0;
  }
  
  .header-actions {
    display: flex;
    gap: $spacing-sm;
  }
}

.profile-content {
  max-width: 800px;
  margin: 0 auto;
  padding: $spacing-lg;
  
  .el-card {
    margin-bottom: $spacing-lg;
    
    &:last-child {
      margin-bottom: 0;
    }
  }
}

.user-info-card {
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    
    .edit-actions {
      display: flex;
      gap: $spacing-sm;
    }
  }
  
  .user-info {
    display: flex;
    gap: $spacing-xl;
    
    .avatar-section {
      flex-shrink: 0;
      
      .avatar-upload {
        position: relative;
        cursor: pointer;
        
        .user-avatar {
          transition: opacity 0.3s ease;
        }
        
        .avatar-overlay {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: rgba(0, 0, 0, 0.5);
          color: white;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          border-radius: 50%;
          opacity: 0;
          transition: opacity 0.3s ease;
          font-size: 12px;
          
          .el-icon {
            margin-bottom: 4px;
          }
        }
        
        &:hover .avatar-overlay {
          opacity: 1;
        }
        
        :deep(.el-upload) {
          display: block;
        }
      }
    }
    
    .info-form {
      flex: 1;
      
      .el-form-item {
        margin-bottom: $spacing-lg;
      }
    }
  }
}

.security-card,
.settings-card {
  .security-items,
  .settings-items {
    .security-item,
    .setting-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: $spacing-md 0;
      border-bottom: 1px solid var(--el-border-color-lighter);
      
      &:last-child {
        border-bottom: none;
      }
      
      .item-info {
        flex: 1;
        
        .item-title {
          font-size: 14px;
          font-weight: 500;
          color: var(--el-text-color-primary);
          margin-bottom: 4px;
        }
        
        .item-desc {
          font-size: 12px;
          color: var(--el-text-color-secondary);
        }
      }
    }
  }
}

.danger-card {
  border-color: var(--el-color-danger-light-7);
  
  :deep(.el-card__header) {
    background: var(--el-color-danger-light-9);
    color: var(--el-color-danger);
  }
  
  .danger-items {
    .danger-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: $spacing-md 0;
      border-bottom: 1px solid var(--el-border-color-lighter);
      
      &:last-child {
        border-bottom: none;
      }
      
      .item-info {
        flex: 1;
        
        .item-title {
          font-size: 14px;
          font-weight: 500;
          color: var(--el-color-danger);
          margin-bottom: 4px;
        }
        
        .item-desc {
          font-size: 12px;
          color: var(--el-text-color-secondary);
        }
      }
    }
  }
}

// 响应式设计
@media (max-width: $breakpoint-md) {
  .profile-content {
    padding: $spacing-md;
  }
  
  .user-info {
    flex-direction: column;
    align-items: center;
    text-align: center;
    
    .avatar-section {
      margin-bottom: $spacing-lg;
    }
    
    .info-form {
      width: 100%;
    }
  }
}

@media (max-width: $breakpoint-sm) {
  .profile-header {
    padding: $spacing-md;
    
    .page-title {
      font-size: 18px;
    }
  }
  
  .profile-content {
    padding: $spacing-sm;
  }
  
  .security-item,
  .setting-item,
  .danger-item {
    flex-direction: column;
    align-items: flex-start;
    gap: $spacing-sm;
    
    .item-info {
      width: 100%;
    }
  }
}
</style>