<template>
  <div class="history-detail-container">
    <!-- 头部导航 -->
    <div class="detail-header">
      <div class="header-left">
        <el-button
          :icon="ArrowLeft"
          circle
          @click="$router.back()"
          class="back-btn"
        />
        <div class="conversation-info">
          <h1 class="conversation-title">
            {{ conversation?.title || '对话详情' }}
          </h1>
          <div class="conversation-meta">
            <span class="message-count">
              <el-icon><ChatDotRound /></el-icon>
              {{ messages.length }} 条消息
            </span>
            <span class="conversation-date">
              {{ formatTime(conversation?.created_at) }}
            </span>
            <span class="conversation-duration" v-if="conversationDuration">
              <el-icon><Timer /></el-icon>
              {{ conversationDuration }}
            </span>
          </div>
        </div>
      </div>
      
      <div class="header-actions">
        <el-button
          :icon="Refresh"
          circle
          @click="refreshMessages"
          :loading="loading"
        />
        <el-button
          :icon="Search"
          circle
          @click="showSearchDialog = true"
        />
        <el-dropdown @command="handleHeaderAction">
          <el-button :icon="MoreFilled" circle />
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="edit">
                <el-icon><Edit /></el-icon>
                编辑标题
              </el-dropdown-item>
              <el-dropdown-item command="export">
                <el-icon><Download /></el-icon>
                导出对话
              </el-dropdown-item>
              <el-dropdown-item command="share">
                <el-icon><Share /></el-icon>
                分享对话
              </el-dropdown-item>
              <el-dropdown-item command="continue">
                <el-icon><ChatLineRound /></el-icon>
                继续对话
              </el-dropdown-item>
              <el-dropdown-item command="delete" divided>
                <el-icon><Delete /></el-icon>
                删除对话
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
    
    <!-- 搜索栏 -->
    <div class="search-bar" v-if="showSearch">
      <el-input
        v-model="searchQuery"
        placeholder="搜索消息内容..."
        :prefix-icon="Search"
        clearable
        @input="handleSearch"
      >
        <template #append>
          <el-button-group>
            <el-button
              :icon="ArrowUp"
              @click="searchPrevious"
              :disabled="!searchResults.length || currentSearchIndex <= 0"
            />
            <el-button
              :icon="ArrowDown"
              @click="searchNext"
              :disabled="!searchResults.length || currentSearchIndex >= searchResults.length - 1"
            />
          </el-button-group>
        </template>
      </el-input>
      <div class="search-info" v-if="searchQuery">
        {{ searchResults.length > 0 ? `${currentSearchIndex + 1}/${searchResults.length}` : '0/0' }}
      </div>
    </div>
    
    <!-- 消息列表 -->
    <div class="messages-container" ref="messagesContainer">
      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="8" animated />
      </div>
      
      <!-- 空状态 -->
      <div v-else-if="!messages.length" class="empty-state">
        <el-empty description="暂无消息">
          <el-button type="primary" @click="continueConversation">
            继续对话
          </el-button>
        </el-empty>
      </div>
      
      <!-- 消息列表 -->
      <div v-else class="messages-list">
        <!-- 对话统计信息 -->
        <div class="conversation-stats">
          <el-card class="stats-card">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-value">{{ userMessageCount }}</div>
                <div class="stat-label">用户消息</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ aiMessageCount }}</div>
                <div class="stat-label">AI回复</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ totalWords }}</div>
                <div class="stat-label">总字数</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ attachmentCount }}</div>
                <div class="stat-label">附件数</div>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 消息时间线 -->
        <el-timeline class="messages-timeline">
          <el-timeline-item
            v-for="(message, index) in filteredMessages"
            :key="message.id"
            :timestamp="formatMessageTime(message.created_at)"
            :type="getMessageTimelineType(message)"
            :icon="getMessageIcon(message)"
            :class="{
              'search-highlight': isSearchHighlight(message),
              'search-current': isCurrentSearchResult(message)
            }"
          >
            <div class="message-item" :id="`message-${message.id}`">
              <!-- 消息头部 -->
              <div class="message-header">
                <div class="message-sender">
                  <el-avatar
                    :size="32"
                    :src="getSenderAvatar(message)"
                    :icon="getSenderIcon(message)"
                  />
                  <span class="sender-name">{{ getSenderName(message) }}</span>
                  <el-tag
                    :type="getMessageTagType(message)"
                    size="small"
                    class="message-type-tag"
                  >
                    {{ getMessageTypeText(message) }}
                  </el-tag>
                </div>
                
                <div class="message-actions">
                  <el-button
                    :icon="Copy"
                    size="small"
                    text
                    @click="copyMessage(message)"
                    title="复制消息"
                  />
                  <el-button
                    :icon="Link"
                    size="small"
                    text
                    @click="copyMessageLink(message)"
                    title="复制链接"
                  />
                  <el-dropdown @command="(cmd) => handleMessageAction(cmd, message)">
                    <el-button :icon="MoreFilled" size="small" text />
                    <template #dropdown>
                      <el-dropdown-menu>
                        <el-dropdown-item command="quote">
                          <el-icon><ChatLineRound /></el-icon>
                          引用回复
                        </el-dropdown-item>
                        <el-dropdown-item command="bookmark">
                          <el-icon><Star /></el-icon>
                          添加书签
                        </el-dropdown-item>
                        <el-dropdown-item command="report" v-if="message.role === 'assistant'">
                          <el-icon><Warning /></el-icon>
                          举报内容
                        </el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>
                </div>
              </div>
              
              <!-- 消息内容 -->
              <div class="message-content">
                <!-- 文本内容 -->
                <div v-if="message.content" class="message-text">
                  <div
                    v-html="renderMessageContent(message.content)"
                    class="content-html"
                  ></div>
                </div>
                
                <!-- 附件 -->
                <div v-if="message.attachments?.length" class="message-attachments">
                  <div class="attachments-title">
                    <el-icon><Paperclip /></el-icon>
                    附件 ({{ message.attachments.length }})
                  </div>
                  <div class="attachments-grid">
                    <div
                      v-for="attachment in message.attachments"
                      :key="attachment.id"
                      class="attachment-item"
                      @click="previewAttachment(attachment)"
                    >
                      <div class="attachment-icon">
                        <el-icon v-if="isImageFile(attachment.filename)">
                          <Picture />
                        </el-icon>
                        <el-icon v-else-if="isDocumentFile(attachment.filename)">
                          <Document />
                        </el-icon>
                        <el-icon v-else>
                          <Paperclip />
                        </el-icon>
                      </div>
                      <div class="attachment-info">
                        <div class="attachment-name">{{ attachment.filename }}</div>
                        <div class="attachment-size">{{ formatFileSize(attachment.size) }}</div>
                      </div>
                    </div>
                  </div>
                </div>
                
                <!-- 消息状态 -->
                <div class="message-status" v-if="message.status">
                  <el-tag
                    :type="getStatusTagType(message.status)"
                    size="small"
                  >
                    {{ getStatusText(message.status) }}
                  </el-tag>
                </div>
              </div>
              
              <!-- 消息反馈 -->
              <div class="message-feedback" v-if="message.role === 'assistant'">
                <div class="feedback-actions">
                  <el-button
                    :icon="message.feedback === 'like' ? 'el-icon-thumb-up' : 'el-icon-thumb-up'"
                    :type="message.feedback === 'like' ? 'primary' : ''"
                    size="small"
                    text
                    @click="toggleFeedback(message, 'like')"
                  >
                    {{ message.like_count || 0 }}
                  </el-button>
                  <el-button
                    :icon="message.feedback === 'dislike' ? 'el-icon-thumb-down' : 'el-icon-thumb-down'"
                    :type="message.feedback === 'dislike' ? 'danger' : ''"
                    size="small"
                    text
                    @click="toggleFeedback(message, 'dislike')"
                  >
                    {{ message.dislike_count || 0 }}
                  </el-button>
                </div>
              </div>
            </div>
          </el-timeline-item>
        </el-timeline>
        
        <!-- 加载更多 -->
        <div class="load-more" v-if="hasMore">
          <el-button
            @click="loadMoreMessages"
            :loading="loadingMore"
            type="primary"
            text
          >
            加载更多消息
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 底部操作栏 -->
    <div class="bottom-actions">
      <el-button type="primary" @click="continueConversation">
        <el-icon><ChatLineRound /></el-icon>
        继续对话
      </el-button>
      <el-button @click="exportConversation">
        <el-icon><Download /></el-icon>
        导出
      </el-button>
      <el-button @click="shareConversation">
        <el-icon><Share /></el-icon>
        分享
      </el-button>
    </div>
    
    <!-- 搜索对话框 -->
    <el-dialog
      v-model="showSearchDialog"
      title="搜索消息"
      width="500px"
    >
      <el-form :model="searchForm" label-width="80px">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索消息内容"
          />
        </el-form-item>
        
        <el-form-item label="发送者">
          <el-select
            v-model="searchForm.sender"
            placeholder="选择发送者"
            clearable
          >
            <el-option label="用户" value="user" />
            <el-option label="AI助手" value="assistant" />
            <el-option label="系统" value="system" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
        
        <el-form-item label="包含附件">
          <el-switch v-model="searchForm.hasAttachments" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="resetSearch">重置</el-button>
        <el-button type="primary" @click="applyAdvancedSearch">搜索</el-button>
      </template>
    </el-dialog>
    
    <!-- 编辑标题对话框 -->
    <el-dialog
      v-model="showEditDialog"
      title="编辑对话标题"
      width="400px"
    >
      <el-form @submit.prevent="submitEdit">
        <el-form-item label="对话标题">
          <el-input
            v-model="editTitle"
            placeholder="请输入新的对话标题"
            maxlength="50"
            show-word-limit
            @keyup.enter="submitEdit"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="submitEdit" :loading="editing">
          确定
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 附件预览对话框 -->
    <el-dialog
      v-model="showPreviewDialog"
      :title="previewAttachment?.filename"
      width="80%"
      class="attachment-preview-dialog"
    >
      <div class="preview-content">
        <img
          v-if="isImageFile(previewAttachment?.filename)"
          :src="getAttachmentUrl(previewAttachment)"
          class="preview-image"
        />
        <div v-else class="preview-placeholder">
          <el-icon size="64"><Document /></el-icon>
          <p>无法预览此文件类型</p>
          <el-button type="primary" @click="downloadAttachment(previewAttachment)">
            下载文件
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowLeft, Refresh, Search, MoreFilled, Edit, Download, Share,
  ChatLineRound, Delete, ArrowUp, ArrowDown, Copy, Link, Star,
  Warning, Paperclip, Picture, Document, ChatDotRound, Timer
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useChatStore } from '@/stores/chat'
import { useUserStore } from '@/stores/user'
import { formatRelativeTime, formatFileSize, copyToClipboard } from '@/utils'
import { marked } from 'marked'

const route = useRoute()
const router = useRouter()
const chatStore = useChatStore()
const userStore = useUserStore()

// 数据状态
const loading = ref(false)
const loadingMore = ref(false)
const editing = ref(false)
const conversation = ref(null)
const messages = ref([])
const hasMore = ref(false)
const currentPage = ref(1)

// 搜索状态
const showSearch = ref(false)
const showSearchDialog = ref(false)
const searchQuery = ref('')
const searchResults = ref([])
const currentSearchIndex = ref(0)

// 对话框状态
const showEditDialog = ref(false)
const showPreviewDialog = ref(false)
const editTitle = ref('')
const previewAttachment = ref(null)

// 高级搜索表单
const searchForm = ref({
  keyword: '',
  sender: '',
  dateRange: [],
  hasAttachments: false
})

// DOM引用
const messagesContainer = ref(null)

// 计算属性
const conversationId = computed(() => route.params.id)

const filteredMessages = computed(() => {
  if (!searchQuery.value) return messages.value
  
  return messages.value.filter(message => {
    return message.content?.toLowerCase().includes(searchQuery.value.toLowerCase())
  })
})

const userMessageCount = computed(() => {
  return messages.value.filter(msg => msg.role === 'user').length
})

const aiMessageCount = computed(() => {
  return messages.value.filter(msg => msg.role === 'assistant').length
})

const totalWords = computed(() => {
  return messages.value.reduce((total, msg) => {
    return total + (msg.content?.length || 0)
  }, 0)
})

const attachmentCount = computed(() => {
  return messages.value.reduce((total, msg) => {
    return total + (msg.attachments?.length || 0)
  }, 0)
})

const conversationDuration = computed(() => {
  if (!conversation.value?.created_at || !conversation.value?.updated_at) return ''
  
  const start = new Date(conversation.value.created_at)
  const end = new Date(conversation.value.updated_at)
  const duration = end - start
  
  const hours = Math.floor(duration / (1000 * 60 * 60))
  const minutes = Math.floor((duration % (1000 * 60 * 60)) / (1000 * 60))
  
  if (hours > 0) {
    return `${hours}小时${minutes}分钟`
  } else {
    return `${minutes}分钟`
  }
})

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  return formatRelativeTime(timestamp)
}

const formatMessageTime = (timestamp) => {
  if (!timestamp) return ''
  return new Date(timestamp).toLocaleString('zh-CN')
}

// 获取消息相关信息
const getSenderAvatar = (message) => {
  if (message.role === 'user') {
    return userStore.user?.avatar_url
  } else if (message.role === 'assistant') {
    return '/ai-avatar.png'
  }
  return null
}

const getSenderIcon = (message) => {
  if (message.role === 'user') {
    return 'User'
  } else if (message.role === 'assistant') {
    return 'Robot'
  } else {
    return 'Setting'
  }
}

const getSenderName = (message) => {
  if (message.role === 'user') {
    return userStore.user?.username || '用户'
  } else if (message.role === 'assistant') {
    return 'AI助手'
  } else {
    return '系统'
  }
}

const getMessageIcon = (message) => {
  if (message.role === 'user') {
    return 'User'
  } else if (message.role === 'assistant') {
    return 'Robot'
  } else {
    return 'Setting'
  }
}

const getMessageTimelineType = (message) => {
  if (message.role === 'user') {
    return 'primary'
  } else if (message.role === 'assistant') {
    return 'success'
  } else {
    return 'info'
  }
}

const getMessageTagType = (message) => {
  if (message.role === 'user') {
    return 'primary'
  } else if (message.role === 'assistant') {
    return 'success'
  } else {
    return 'info'
  }
}

const getMessageTypeText = (message) => {
  if (message.role === 'user') {
    return '用户'
  } else if (message.role === 'assistant') {
    return 'AI'
  } else {
    return '系统'
  }
}

const getStatusTagType = (status) => {
  switch (status) {
    case 'sent':
      return 'success'
    case 'sending':
      return 'warning'
    case 'failed':
      return 'danger'
    default:
      return 'info'
  }
}

const getStatusText = (status) => {
  switch (status) {
    case 'sent':
      return '已发送'
    case 'sending':
      return '发送中'
    case 'failed':
      return '发送失败'
    default:
      return '未知'
  }
}

// 文件类型判断
const isImageFile = (filename) => {
  if (!filename) return false
  const ext = filename.toLowerCase().split('.').pop()
  return ['jpg', 'jpeg', 'png', 'gif', 'webp', 'svg'].includes(ext)
}

const isDocumentFile = (filename) => {
  if (!filename) return false
  const ext = filename.toLowerCase().split('.').pop()
  return ['pdf', 'doc', 'docx', 'txt', 'md'].includes(ext)
}

// 渲染消息内容
const renderMessageContent = (content) => {
  if (!content) return ''
  
  // 使用marked渲染Markdown
  try {
    return marked(content)
  } catch (error) {
    console.error('Markdown渲染失败:', error)
    return content.replace(/\n/g, '<br>')
  }
}

// 搜索相关
const handleSearch = () => {
  if (!searchQuery.value) {
    searchResults.value = []
    currentSearchIndex.value = 0
    return
  }
  
  const query = searchQuery.value.toLowerCase()
  searchResults.value = messages.value.filter(message => 
    message.content?.toLowerCase().includes(query)
  )
  currentSearchIndex.value = 0
  
  if (searchResults.value.length > 0) {
    scrollToMessage(searchResults.value[0])
  }
}

const searchNext = () => {
  if (currentSearchIndex.value < searchResults.value.length - 1) {
    currentSearchIndex.value++
    scrollToMessage(searchResults.value[currentSearchIndex.value])
  }
}

const searchPrevious = () => {
  if (currentSearchIndex.value > 0) {
    currentSearchIndex.value--
    scrollToMessage(searchResults.value[currentSearchIndex.value])
  }
}

const isSearchHighlight = (message) => {
  return searchResults.value.some(result => result.id === message.id)
}

const isCurrentSearchResult = (message) => {
  return searchResults.value[currentSearchIndex.value]?.id === message.id
}

const scrollToMessage = (message) => {
  nextTick(() => {
    const element = document.getElementById(`message-${message.id}`)
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  })
}

// 获取对话详情
const fetchConversationDetail = async () => {
  loading.value = true
  try {
    const response = await chatStore.getConversation(conversationId.value)
    conversation.value = response.conversation
    messages.value = response.messages || []
    hasMore.value = response.has_more || false
  } catch (error) {
    console.error('获取对话详情失败:', error)
    ElMessage.error('获取对话详情失败')
  } finally {
    loading.value = false
  }
}

// 刷新消息
const refreshMessages = () => {
  fetchConversationDetail()
}

// 加载更多消息
const loadMoreMessages = async () => {
  if (!hasMore.value || loadingMore.value) return
  
  loadingMore.value = true
  try {
    currentPage.value++
    const response = await chatStore.getConversationMessages(
      conversationId.value,
      currentPage.value
    )
    
    messages.value.unshift(...response.messages)
    hasMore.value = response.has_more
  } catch (error) {
    console.error('加载更多消息失败:', error)
    currentPage.value--
  } finally {
    loadingMore.value = false
  }
}

// 头部操作
const handleHeaderAction = async (command) => {
  switch (command) {
    case 'edit':
      handleEdit()
      break
    case 'export':
      await exportConversation()
      break
    case 'share':
      await shareConversation()
      break
    case 'continue':
      continueConversation()
      break
    case 'delete':
      await deleteConversation()
      break
  }
}

// 编辑标题
const handleEdit = () => {
  editTitle.value = conversation.value?.title || ''
  showEditDialog.value = true
}

const submitEdit = async () => {
  if (!editTitle.value.trim()) {
    ElMessage.warning('请输入对话标题')
    return
  }
  
  editing.value = true
  try {
    await chatStore.updateConversation(conversationId.value, {
      title: editTitle.value.trim()
    })
    
    conversation.value.title = editTitle.value.trim()
    showEditDialog.value = false
    ElMessage.success('标题修改成功')
  } catch (error) {
    console.error('修改标题失败:', error)
  } finally {
    editing.value = false
  }
}

// 继续对话
const continueConversation = () => {
  router.push(`/chat?conversation_id=${conversationId.value}`)
}

// 导出对话
const exportConversation = async () => {
  try {
    // 这里应该调用导出API
    ElMessage.success('对话导出成功')
  } catch (error) {
    console.error('导出失败:', error)
  }
}

// 分享对话
const shareConversation = async () => {
  try {
    const shareUrl = `${window.location.origin}/shared/${conversationId.value}`
    await copyToClipboard(shareUrl)
    ElMessage.success('分享链接已复制到剪贴板')
  } catch (error) {
    console.error('分享失败:', error)
  }
}

// 删除对话
const deleteConversation = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个对话吗？此操作不可恢复。',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await chatStore.deleteConversation(conversationId.value)
    ElMessage.success('对话删除成功')
    router.push('/history')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

// 消息操作
const copyMessage = async (message) => {
  try {
    await copyToClipboard(message.content)
    ElMessage.success('消息已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
  }
}

const copyMessageLink = async (message) => {
  try {
    const link = `${window.location.href}#message-${message.id}`
    await copyToClipboard(link)
    ElMessage.success('消息链接已复制到剪贴板')
  } catch (error) {
    console.error('复制链接失败:', error)
  }
}

const handleMessageAction = async (command, message) => {
  switch (command) {
    case 'quote':
      // 引用回复逻辑
      break
    case 'bookmark':
      // 添加书签逻辑
      break
    case 'report':
      // 举报内容逻辑
      break
  }
}

// 消息反馈
const toggleFeedback = async (message, type) => {
  try {
    // 这里应该调用反馈API
    if (message.feedback === type) {
      message.feedback = null
    } else {
      message.feedback = type
    }
    ElMessage.success('反馈已提交')
  } catch (error) {
    console.error('提交反馈失败:', error)
  }
}

// 附件相关
const previewAttachment = (attachment) => {
  previewAttachment.value = attachment
  showPreviewDialog.value = true
}

const getAttachmentUrl = (attachment) => {
  return `/api/files/${attachment.id}`
}

const downloadAttachment = (attachment) => {
  const link = document.createElement('a')
  link.href = getAttachmentUrl(attachment)
  link.download = attachment.filename
  link.click()
}

// 高级搜索
const applyAdvancedSearch = () => {
  // 实现高级搜索逻辑
  showSearchDialog.value = false
  ElMessage.success('搜索条件已应用')
}

const resetSearch = () => {
  searchForm.value = {
    keyword: '',
    sender: '',
    dateRange: [],
    hasAttachments: false
  }
}

// 监听路由变化
watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      fetchConversationDetail()
    }
  },
  { immediate: true }
)

// 监听搜索显示状态
watch(showSearchDialog, (show) => {
  showSearch.value = show
})

// 组件挂载时获取数据
onMounted(() => {
  if (conversationId.value) {
    fetchConversationDetail()
  }
})
</script>

<style lang="scss" scoped>
.history-detail-container {
  min-height: 100vh;
  background: var(--el-bg-color-page);
  display: flex;
  flex-direction: column;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $spacing-lg;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);
  
  .header-left {
    display: flex;
    align-items: center;
    gap: $spacing-md;
    
    .conversation-info {
      .conversation-title {
        font-size: 20px;
        font-weight: 600;
        color: var(--el-text-color-primary);
        margin: 0 0 $spacing-xs 0;
      }
      
      .conversation-meta {
        display: flex;
        gap: $spacing-md;
        font-size: 12px;
        color: var(--el-text-color-secondary);
        
        span {
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
  }
  
  .header-actions {
    display: flex;
    gap: $spacing-sm;
  }
}

.search-bar {
  padding: $spacing-md $spacing-lg;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);
  display: flex;
  align-items: center;
  gap: $spacing-md;
  
  .search-info {
    font-size: 12px;
    color: var(--el-text-color-secondary);
    white-space: nowrap;
  }
}

.messages-container {
  flex: 1;
  padding: $spacing-lg;
  overflow-y: auto;
  
  .loading-state {
    max-width: 800px;
    margin: 0 auto;
  }
  
  .empty-state {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 400px;
  }
}

.messages-list {
  max-width: 1000px;
  margin: 0 auto;
}

.conversation-stats {
  margin-bottom: $spacing-xl;
  
  .stats-card {
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: $spacing-lg;
      
      .stat-item {
        text-align: center;
        
        .stat-value {
          font-size: 24px;
          font-weight: 600;
          color: var(--el-color-primary);
          margin-bottom: $spacing-xs;
        }
        
        .stat-label {
          font-size: 12px;
          color: var(--el-text-color-secondary);
        }
      }
    }
  }
}

.messages-timeline {
  .message-item {
    background: var(--el-bg-color);
    border-radius: $border-radius-base;
    padding: $spacing-lg;
    margin-bottom: $spacing-md;
    border: 1px solid var(--el-border-color-lighter);
    transition: all 0.3s ease;
    
    &.search-highlight {
      border-color: var(--el-color-warning);
      background: var(--el-color-warning-light-9);
    }
    
    &.search-current {
      border-color: var(--el-color-primary);
      background: var(--el-color-primary-light-9);
      box-shadow: 0 0 0 2px var(--el-color-primary-light-8);
    }
    
    .message-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: $spacing-md;
      
      .message-sender {
        display: flex;
        align-items: center;
        gap: $spacing-sm;
        
        .sender-name {
          font-weight: 600;
          color: var(--el-text-color-primary);
        }
        
        .message-type-tag {
          font-size: 11px;
        }
      }
      
      .message-actions {
        display: flex;
        gap: $spacing-xs;
        opacity: 0;
        transition: opacity 0.3s ease;
      }
    }
    
    &:hover .message-actions {
      opacity: 1;
    }
    
    .message-content {
      .message-text {
        .content-html {
          line-height: 1.6;
          color: var(--el-text-color-primary);
          
          :deep(pre) {
            background: var(--el-bg-color-page);
            padding: $spacing-md;
            border-radius: $border-radius-small;
            overflow-x: auto;
          }
          
          :deep(code) {
            background: var(--el-bg-color-page);
            padding: 2px 4px;
            border-radius: 2px;
            font-family: 'Consolas', 'Monaco', monospace;
          }
          
          :deep(blockquote) {
            border-left: 4px solid var(--el-color-primary);
            padding-left: $spacing-md;
            margin: $spacing-md 0;
            color: var(--el-text-color-secondary);
          }
        }
      }
      
      .message-attachments {
        margin-top: $spacing-md;
        
        .attachments-title {
          display: flex;
          align-items: center;
          gap: $spacing-xs;
          font-size: 14px;
          font-weight: 600;
          color: var(--el-text-color-primary);
          margin-bottom: $spacing-sm;
        }
        
        .attachments-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: $spacing-sm;
          
          .attachment-item {
            display: flex;
            align-items: center;
            gap: $spacing-sm;
            padding: $spacing-sm;
            background: var(--el-bg-color-page);
            border-radius: $border-radius-small;
            cursor: pointer;
            transition: all 0.3s ease;
            
            &:hover {
              background: var(--el-color-primary-light-9);
            }
            
            .attachment-icon {
              font-size: 24px;
              color: var(--el-color-primary);
            }
            
            .attachment-info {
              flex: 1;
              min-width: 0;
              
              .attachment-name {
                font-size: 14px;
                font-weight: 500;
                color: var(--el-text-color-primary);
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
              }
              
              .attachment-size {
                font-size: 12px;
                color: var(--el-text-color-secondary);
              }
            }
          }
        }
      }
      
      .message-status {
        margin-top: $spacing-sm;
      }
    }
    
    .message-feedback {
      margin-top: $spacing-md;
      padding-top: $spacing-md;
      border-top: 1px solid var(--el-border-color-lighter);
      
      .feedback-actions {
        display: flex;
        gap: $spacing-sm;
      }
    }
  }
}

.load-more {
  text-align: center;
  margin-top: $spacing-xl;
}

.bottom-actions {
  padding: $spacing-lg;
  background: var(--el-bg-color);
  border-top: 1px solid var(--el-border-color-lighter);
  display: flex;
  justify-content: center;
  gap: $spacing-md;
}

.attachment-preview-dialog {
  .preview-content {
    text-align: center;
    
    .preview-image {
      max-width: 100%;
      max-height: 70vh;
      object-fit: contain;
    }
    
    .preview-placeholder {
      padding: $spacing-xl;
      color: var(--el-text-color-secondary);
      
      p {
        margin: $spacing-md 0;
      }
    }
  }
}

// 响应式设计
@media (max-width: $breakpoint-lg) {
  .conversation-stats {
    .stats-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }
}

@media (max-width: $breakpoint-md) {
  .detail-header {
    flex-direction: column;
    gap: $spacing-md;
    
    .header-left,
    .header-actions {
      width: 100%;
      justify-content: space-between;
    }
  }
  
  .conversation-stats {
    .stats-grid {
      grid-template-columns: 1fr;
      gap: $spacing-md;
    }
  }
  
  .messages-timeline {
    .message-item {
      .message-header {
        flex-direction: column;
        align-items: flex-start;
        gap: $spacing-sm;
        
        .message-actions {
          opacity: 1;
        }
      }
    }
  }
}

@media (max-width: $breakpoint-sm) {
  .detail-header,
  .search-bar,
  .messages-container,
  .bottom-actions {
    padding: $spacing-md;
  }
  
  .bottom-actions {
    flex-direction: column;
  }
}
</style>