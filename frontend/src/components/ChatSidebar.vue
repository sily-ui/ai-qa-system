<template>
  <div class="chat-sidebar-container">
    <!-- 侧边栏头部 -->
    <div class="sidebar-header">
      <div class="logo">
        <el-icon size="24"><ChatDotRound /></el-icon>
        <span v-if="!themeStore.sidebarCollapsed" class="logo-text">AI问答</span>
      </div>
      
      <div class="header-actions">
        <el-tooltip 
          :content="themeStore.sidebarCollapsed ? '展开侧边栏' : '收起侧边栏'"
          placement="bottom"
        >
          <el-button
            :icon="themeStore.sidebarCollapsed ? Expand : Fold"
            circle
            size="small"
            @click="themeStore.toggleSidebar"
            class="collapse-btn"
          />
        </el-tooltip>
        
        <el-button
          v-if="!themeStore.sidebarCollapsed"
          :icon="EditPen"
          circle
          size="small"
          type="primary"
          @click="createNewConversation"
          class="new-chat-btn"
        />
        
        <!-- 移动端关闭按钮 -->
        <el-button
          :icon="Close"
          circle
          size="small"
          @click="$emit('close')"
          class="close-btn"
        />
      </div>
    </div>
    
    <!-- 搜索框 -->
    <div v-if="!themeStore.sidebarCollapsed" class="search-box">
      <el-input
        v-model="searchQuery"
        placeholder="搜索对话..."
        :prefix-icon="Search"
        clearable
        size="small"
      />
    </div>
    
    <!-- 对话列表 -->
    <div class="conversations-list">
      <div v-if="!themeStore.sidebarCollapsed" class="list-header">
        <span class="list-title">最近对话</span>
        <el-button
          :icon="Refresh"
          circle
          size="small"
          @click="refreshConversations"
          :loading="chatStore.loading"
        />
      </div>
      
      <div class="conversations-content">
        <div v-if="chatStore.loading" class="loading-state">
          <el-skeleton :rows="5" animated />
        </div>
        
        <div v-else-if="!filteredConversations.length" class="empty-state">
          <div v-if="!themeStore.sidebarCollapsed">
            <el-icon size="32"><ChatDotRound /></el-icon>
            <p>暂无对话</p>
            <el-button type="primary" size="small" @click="createNewConversation">
              开始新对话
            </el-button>
          </div>
        </div>
        
        <div v-else class="conversation-items">
          <div
            v-for="conversation in filteredConversations"
            :key="conversation.id"
            class="conversation-item"
            :class="{ active: isCurrentConversation(conversation) }"
            @click="selectConversation(conversation)"
          >
            <div class="conversation-icon">
              <el-icon><ChatDotRound /></el-icon>
            </div>
            
            <div v-if="!themeStore.sidebarCollapsed" class="conversation-content">
              <div class="conversation-title">
                {{ conversation.title || '新对话' }}
              </div>
              <div class="conversation-preview">
                {{ getConversationPreview(conversation) }}
              </div>
              <div class="conversation-time">
                {{ formatRelativeTime(conversation.updated_at) }}
              </div>
            </div>
            
            <div v-if="!themeStore.sidebarCollapsed" class="conversation-actions">
              <el-dropdown @command="(cmd) => handleConversationAction(cmd, conversation)">
                <el-button :icon="MoreFilled" circle size="small" />
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="rename">
                      <el-icon><EditPen /></el-icon>
                      重命名
                    </el-dropdown-item>
                    <el-dropdown-item command="delete" divided>
                      <el-icon><Delete /></el-icon>
                      删除
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 侧边栏底部 -->
    <div class="sidebar-footer">
      <div v-if="!themeStore.sidebarCollapsed" class="user-info">
        <el-avatar :src="getUserAvatar(userStore.user)" :size="32">
          {{ formatUserName(userStore.user).charAt(0) }}
        </el-avatar>
        <div class="user-details">
          <div class="user-name">{{ formatUserName(userStore.user) }}</div>
          <div class="user-status">在线</div>
        </div>
      </div>
      
      <div class="footer-actions">
        <el-tooltip content="设置" placement="top">
          <el-button
            :icon="Setting"
            circle
            size="small"
            @click="$router.push('/profile')"
          />
        </el-tooltip>
      </div>
    </div>
    
    <!-- 重命名对话对话框 -->
    <el-dialog
      v-model="renameDialogVisible"
      title="重命名对话"
      width="400px"
      :before-close="handleRenameCancel"
    >
      <el-form @submit.prevent="handleRenameSubmit">
        <el-form-item label="对话标题">
          <el-input
            v-model="renameTitle"
            placeholder="请输入新的对话标题"
            maxlength="50"
            show-word-limit
            @keyup.enter="handleRenameSubmit"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleRenameCancel">取消</el-button>
        <el-button type="primary" @click="handleRenameSubmit" :loading="renameLoading">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  ChatDotRound, Expand, Fold, EditPen, Close, Search,
  Refresh, MoreFilled, Delete, Setting
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useChatStore } from '@/stores/chat'
import { useThemeStore } from '@/stores/theme'
import { formatUserName, getUserAvatar } from '@/utils/auth'
import { formatRelativeTime } from '@/utils'

defineEmits(['close'])

const router = useRouter()
const userStore = useUserStore()
const chatStore = useChatStore()
const themeStore = useThemeStore()

// 搜索相关
const searchQuery = ref('')

// 重命名对话相关
const renameDialogVisible = ref(false)
const renameTitle = ref('')
const renameLoading = ref(false)
const currentRenameConversation = ref(null)

// 过滤后的对话列表
const filteredConversations = computed(() => {
  if (!searchQuery.value) {
    return chatStore.conversations
  }
  
  const query = searchQuery.value.toLowerCase()
  return chatStore.conversations.filter(conversation => 
    conversation.title?.toLowerCase().includes(query) ||
    conversation.description?.toLowerCase().includes(query)
  )
})

// 检查是否为当前对话
const isCurrentConversation = (conversation) => {
  return chatStore.currentConversation?.id === conversation.id
}

// 获取对话预览文本
const getConversationPreview = (conversation) => {
  if (conversation.description) {
    return conversation.description
  }
  
  // 如果有消息，显示最后一条消息的预览
  if (conversation.messages && conversation.messages.length > 0) {
    const lastMessage = conversation.messages[conversation.messages.length - 1]
    return lastMessage.content.substring(0, 50) + (lastMessage.content.length > 50 ? '...' : '')
  }
  
  return '暂无消息'
}

// 创建新对话
const createNewConversation = async () => {
  try {
    const conversation = await chatStore.createConversation()
    chatStore.setCurrentConversation(conversation)
    ElMessage.success('已创建新对话')
  } catch (error) {
    console.error('创建对话失败:', error)
  }
}

// 选择对话
const selectConversation = (conversation) => {
  chatStore.setCurrentConversation(conversation)
}

// 刷新对话列表
const refreshConversations = () => {
  chatStore.fetchConversations()
}

// 处理对话操作
const handleConversationAction = (command, conversation) => {
  switch (command) {
    case 'rename':
      handleRenameConversation(conversation)
      break
    case 'delete':
      handleDeleteConversation(conversation)
      break
  }
}

// 重命名对话
const handleRenameConversation = (conversation) => {
  currentRenameConversation.value = conversation
  renameTitle.value = conversation.title || ''
  renameDialogVisible.value = true
}

// 提交重命名
const handleRenameSubmit = async () => {
  if (!renameTitle.value.trim()) {
    ElMessage.warning('请输入对话标题')
    return
  }
  
  renameLoading.value = true
  try {
    await chatStore.updateConversation(currentRenameConversation.value.id, {
      title: renameTitle.value.trim()
    })
    
    ElMessage.success('重命名成功')
    renameDialogVisible.value = false
  } catch (error) {
    console.error('重命名失败:', error)
  } finally {
    renameLoading.value = false
  }
}

// 取消重命名
const handleRenameCancel = () => {
  renameDialogVisible.value = false
  renameTitle.value = ''
  currentRenameConversation.value = null
}

// 删除对话
const handleDeleteConversation = async (conversation) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除对话"${conversation.title || '新对话'}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await chatStore.deleteConversation(conversation.id)
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除对话失败:', error)
    }
  }
}

// 组件挂载时获取对话列表
onMounted(() => {
  if (!chatStore.conversations.length) {
    chatStore.fetchConversations()
  }
})
</script>

<style lang="scss" scoped>
.chat-sidebar-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--el-bg-color);
}

.sidebar-header {
  padding: $spacing-md;
  border-bottom: 1px solid var(--el-border-color-lighter);
  display: flex;
  align-items: center;
  justify-content: space-between;
  
  .logo {
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    color: var(--el-color-primary);
    
    .logo-text {
      font-size: 16px;
      font-weight: 600;
    }
  }
  
  .header-actions {
    display: flex;
    gap: $spacing-xs;
    
    .close-btn {
      display: none;
    }
  }
}

.search-box {
  padding: $spacing-md;
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.conversations-list {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  
  .list-header {
    padding: $spacing-md $spacing-md $spacing-sm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    
    .list-title {
      font-size: 12px;
      color: var(--el-text-color-secondary);
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
  }
  
  .conversations-content {
    flex: 1;
    overflow-y: auto;
    
    .loading-state {
      padding: $spacing-md;
    }
    
    .empty-state {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 200px;
      color: var(--el-text-color-secondary);
      
      p {
        margin: $spacing-sm 0;
      }
    }
  }
}

.conversation-items {
  .conversation-item {
    display: flex;
    align-items: center;
    padding: $spacing-sm $spacing-md;
    cursor: pointer;
    transition: background-color 0.2s ease;
    position: relative;
    
    &:hover {
      background: var(--el-bg-color-page);
      
      .conversation-actions {
        opacity: 1;
      }
    }
    
    &.active {
      background: var(--el-color-primary-light-9);
      border-right: 2px solid var(--el-color-primary);
      
      .conversation-title {
        color: var(--el-color-primary);
      }
    }
    
    .conversation-icon {
      margin-right: $spacing-sm;
      color: var(--el-text-color-secondary);
      flex-shrink: 0;
    }
    
    .conversation-content {
      flex: 1;
      min-width: 0;
      
      .conversation-title {
        font-size: 14px;
        font-weight: 500;
        color: var(--el-text-color-primary);
        margin-bottom: 2px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .conversation-preview {
        font-size: 12px;
        color: var(--el-text-color-secondary);
        margin-bottom: 2px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .conversation-time {
        font-size: 11px;
        color: var(--el-text-color-placeholder);
      }
    }
    
    .conversation-actions {
      opacity: 0;
      transition: opacity 0.2s ease;
      flex-shrink: 0;
    }
  }
}

.sidebar-footer {
  padding: $spacing-md;
  border-top: 1px solid var(--el-border-color-lighter);
  display: flex;
  align-items: center;
  justify-content: space-between;
  
  .user-info {
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    flex: 1;
    min-width: 0;
    
    .user-details {
      flex: 1;
      min-width: 0;
      
      .user-name {
        font-size: 14px;
        font-weight: 500;
        color: var(--el-text-color-primary);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .user-status {
        font-size: 12px;
        color: var(--el-color-success);
      }
    }
  }
  
  .footer-actions {
    flex-shrink: 0;
  }
}

// 收起状态样式
.chat-sidebar-container {
  &:has(.sidebar-header .collapse-btn) {
    .conversation-item {
      justify-content: center;
      padding: $spacing-sm;
      
      .conversation-icon {
        margin: 0;
      }
    }
    
    .sidebar-footer {
      justify-content: center;
      
      .user-info {
        display: none;
      }
    }
  }
}

// 响应式设计
@media (max-width: $breakpoint-md) {
  .sidebar-header {
    .header-actions {
      .collapse-btn {
        display: none;
      }
      
      .close-btn {
        display: block;
      }
    }
  }
}
</style>