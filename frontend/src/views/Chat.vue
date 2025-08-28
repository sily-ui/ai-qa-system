<template>
  <div class="chat-container">
    <!-- 侧边栏 -->
    <div 
      class="chat-sidebar" 
      :class="{ collapsed: themeStore.sidebarCollapsed, show: showSidebar }"
    >
      <ChatSidebar @close="showSidebar = false" />
    </div>
    
    <!-- 主聊天区域 -->
    <div class="chat-main">
      <!-- 头部 -->
      <div class="chat-header">
        <div class="header-left">
          <el-button
            :icon="Menu"
            circle
            @click="toggleSidebar"
            class="sidebar-toggle"
          />
          <div class="conversation-info">
            <h3 v-if="chatStore.currentConversation">
              {{ chatStore.currentConversation.title }}
            </h3>
            <h3 v-else>新对话</h3>
            <span v-if="chatStore.isConnected" class="status online">
              <el-icon><Connection /></el-icon>
              已连接
            </span>
            <span v-else class="status offline">
              <el-icon><Close /></el-icon>
              未连接
            </span>
          </div>
        </div>
        
        <div class="header-right">
          <el-tooltip content="在线用户" placement="bottom">
            <div class="online-users">
              <el-icon><User /></el-icon>
              <span>{{ chatStore.onlineUsers }}</span>
            </div>
          </el-tooltip>
          
          <el-button
            :icon="themeStore.isDark ? Sunny : Moon"
            circle
            @click="themeStore.toggleTheme"
          />
          
          <el-dropdown @command="handleUserCommand">
            <div class="user-avatar">
              <el-avatar 
                :src="getUserAvatar(userStore.user)"
                :size="32"
              >
                {{ formatUserName(userStore.user).charAt(0) }}
              </el-avatar>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人资料
                </el-dropdown-item>
                <el-dropdown-item command="conversations">
                  <el-icon><ChatDotRound /></el-icon>
                  对话历史
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
      
      <!-- 消息区域 -->
      <div class="chat-messages" ref="messagesRef">
        <div v-if="!chatStore.currentMessages.length" class="empty-state">
          <div class="empty-icon">
            <el-icon size="64"><ChatDotRound /></el-icon>
          </div>
          <h3>开始新对话</h3>
          <p>发送消息开始与AI助手对话</p>
        </div>
        
        <div v-else>
          <MessageItem
            v-for="message in chatStore.currentMessages"
            :key="message.id"
            :message="message"
            @retry="handleRetryMessage"
            @copy="handleCopyMessage"
            @delete="handleDeleteMessage"
          />
        </div>
        
        <!-- 正在输入指示器 -->
        <div v-if="chatStore.sending" class="typing-indicator">
          <div class="message-item assistant">
            <div class="message-avatar">
              <el-avatar :size="32">
                <el-icon><Service /></el-icon>
              </el-avatar>
            </div>
            <div class="message-bubble">
              <div class="loading-dots">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
              </div>
              <span class="typing-text">AI正在思考...</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="chat-input">
        <ChatInput
          @send="handleSendMessage"
          @upload="handleUploadFile"
          :disabled="!chatStore.isConnected"
        />
      </div>
    </div>
    
    <!-- 移动端遮罩 -->
    <div 
      v-if="showSidebar" 
      class="sidebar-overlay"
      @click="showSidebar = false"
    ></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  Menu, Moon, Sunny, User, Connection, Close,
  ChatDotRound, SwitchButton, Service
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useChatStore } from '@/stores/chat'
import { useThemeStore } from '@/stores/theme'
import { formatUserName, getUserAvatar } from '@/utils/auth'
import { scrollToBottom } from '@/utils'
import ChatSidebar from '@/components/ChatSidebar.vue'
import MessageItem from '@/components/MessageItem.vue'
import ChatInput from '@/components/ChatInput.vue'

const router = useRouter()
const userStore = useUserStore()
const chatStore = useChatStore()
const themeStore = useThemeStore()

const messagesRef = ref()
const showSidebar = ref(false)

// 切换侧边栏
const toggleSidebar = () => {
  if (window.innerWidth <= 992) {
    showSidebar.value = !showSidebar.value
  } else {
    themeStore.toggleSidebar()
  }
}

// 处理用户菜单命令
const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'conversations':
      router.push('/conversations')
      break
    case 'logout':
      handleLogout()
      break
  }
}

// 处理退出登录
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要退出登录吗？',
      '确认退出',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    chatStore.disconnectWebSocket()
    userStore.logout()
    router.push('/login')
  } catch {
    // 用户取消
  }
}

// 处理发送消息
const handleSendMessage = async (content, files = null) => {
  if (!content.trim() && !files?.length) return
  
  try {
    await chatStore.sendMessage(content, files ? 'image' : 'text', files)
    
    // 滚动到底部
    nextTick(() => {
      scrollToBottom(messagesRef.value)
    })
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败')
  }
}

// 处理文件上传
const handleUploadFile = (files) => {
  // 这里可以添加文件上传逻辑
  console.log('上传文件:', files)
}

// 处理重试消息
const handleRetryMessage = (message) => {
  if (message.role === 'user') {
    handleSendMessage(message.content)
  }
}

// 处理复制消息
const handleCopyMessage = async (message) => {
  try {
    await navigator.clipboard.writeText(message.content)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}

// 处理删除消息
const handleDeleteMessage = async (message) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条消息吗？',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 这里添加删除消息的API调用
    ElMessage.success('消息已删除')
  } catch {
    // 用户取消
  }
}

// 监听消息变化，自动滚动到底部
watch(
  () => chatStore.currentMessages.length,
  () => {
    nextTick(() => {
      scrollToBottom(messagesRef.value)
    })
  }
)

// 监听窗口大小变化
const handleResize = () => {
  if (window.innerWidth > 992) {
    showSidebar.value = false
  }
}

// 组件挂载
onMounted(async () => {
  // 确保用户认证完成后再连接WebSocket
  if (userStore.isAuthenticated) {
    // 连接WebSocket
    chatStore.connectWebSocket()
    
    // 获取对话列表
    chatStore.fetchConversations()
  }
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
})

// 监听用户认证状态变化
watch(
  () => userStore.isAuthenticated,
  (isAuthenticated) => {
    if (isAuthenticated) {
      // 用户登录后连接WebSocket
      chatStore.connectWebSocket()
      chatStore.fetchConversations()
    } else {
      // 用户登出后断开WebSocket
      chatStore.disconnectWebSocket()
    }
  }
)

// 组件卸载
onUnmounted(() => {
  // 断开WebSocket连接
  chatStore.disconnectWebSocket()
  
  // 移除事件监听
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.chat-container {
  height: 100vh;
  display: flex;
  background: var(--el-bg-color-page);
}

.chat-sidebar {
  width: $chat-sidebar-width;
  background: var(--el-bg-color);
  border-right: 1px solid var(--el-border-color-lighter);
  transition: width 0.3s ease;
  
  &.collapsed {
    width: $chat-sidebar-collapsed-width;
  }
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.chat-header {
  height: $chat-header-height;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 $spacing-lg;
  
  .header-left {
    display: flex;
    align-items: center;
    gap: $spacing-md;
    
    .sidebar-toggle {
      display: none;
    }
    
    .conversation-info {
      h3 {
        margin: 0;
        font-size: 16px;
        color: var(--el-text-color-primary);
      }
      
      .status {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 12px;
        margin-top: 2px;
        
        &.online {
          color: var(--el-color-success);
        }
        
        &.offline {
          color: var(--el-color-danger);
        }
      }
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: $spacing-md;
    
    .online-users {
      display: flex;
      align-items: center;
      gap: 4px;
      padding: 4px 8px;
      background: var(--el-bg-color-page);
      border-radius: 12px;
      font-size: 12px;
      color: var(--el-text-color-secondary);
    }
    
    .user-avatar {
      cursor: pointer;
    }
  }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: $spacing-lg;
  
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--el-text-color-secondary);
    
    .empty-icon {
      margin-bottom: $spacing-lg;
      opacity: 0.5;
    }
    
    h3 {
      margin-bottom: $spacing-sm;
      color: var(--el-text-color-primary);
    }
  }
}

.typing-indicator {
  .message-item {
    margin-bottom: $message-spacing;
    display: flex;
    justify-content: flex-start;
    
    .message-bubble {
      background: var(--chat-ai-message-bg, $ai-message-bg);
      color: var(--el-text-color-primary);
      padding: $spacing-sm $spacing-md;
      border-radius: $message-bubble-radius;
      border-bottom-left-radius: 4px;
      display: flex;
      align-items: center;
      gap: $spacing-sm;
      
      .typing-text {
        font-size: 12px;
        color: var(--el-text-color-secondary);
      }
    }
  }
}

.chat-input {
  background: var(--el-bg-color);
  border-top: 1px solid var(--el-border-color-lighter);
  padding: $spacing-lg;
}

.sidebar-overlay {
  display: none;
}

// 响应式设计
@media (max-width: $breakpoint-md) {
  .chat-sidebar {
    position: fixed;
    left: 0;
    top: 0;
    height: 100vh;
    z-index: $z-index-top;
    transform: translateX(-100%);
    transition: transform 0.3s ease;
    
    &.show {
      transform: translateX(0);
    }
  }
  
  .chat-main {
    width: 100%;
  }
  
  .chat-header {
    .header-left {
      .sidebar-toggle {
        display: block;
      }
    }
  }
  
  .sidebar-overlay {
    display: block;
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    z-index: $z-index-top - 1;
  }
}

@media (max-width: $breakpoint-sm) {
  .chat-messages {
    padding: $spacing-md;
  }
  
  .chat-input {
    padding: $spacing-md;
  }
  
  .chat-header {
    padding: 0 $spacing-md;
    
    .header-right {
      gap: $spacing-sm;
      
      .online-users {
        display: none;
      }
    }
  }
}
</style>