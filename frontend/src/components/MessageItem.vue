<template>
  <div class="message-item" :class="messageClasses">
    <!-- 消息头部 -->
    <div class="message-header" v-if="showHeader">
      <div class="message-avatar">
        <el-avatar 
          :size="32" 
          :src="message.avatar" 
          :icon="message.type === 'user' ? UserFilled : Service"
        />
      </div>
      <div class="message-info">
        <span class="message-sender">{{ senderName }}</span>
        <span class="message-time">{{ formatTime(message.timestamp) }}</span>
      </div>
      <div class="message-actions" v-if="showActions">
        <el-dropdown trigger="click" @command="handleAction">
          <el-button text size="small" class="action-btn">
            <el-icon><MoreFilled /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="copy" v-if="message.type !== 'thinking'">
                <el-icon><CopyDocument /></el-icon>
                复制消息
              </el-dropdown-item>
              <el-dropdown-item command="retry" v-if="message.type === 'assistant' && message.status === 'failed'">
                <el-icon><RefreshRight /></el-icon>
                重新生成
              </el-dropdown-item>
              <el-dropdown-item command="delete" divided>
                <el-icon><Delete /></el-icon>
                删除消息
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <!-- 消息内容 -->
    <div class="message-content">
      <!-- 思考中状态 -->
      <div v-if="message.type === 'thinking'" class="thinking-indicator">
        <div class="thinking-dots">
          <span></span>
          <span></span>
          <span></span>
        </div>
        <span class="thinking-text">AI正在思考中...</span>
      </div>

      <!-- 错误消息 -->
      <div v-else-if="message.type === 'error'" class="error-content">
        <el-icon class="error-icon"><WarningFilled /></el-icon>
        <div class="error-text">
          <p class="error-title">{{ message.title || '发生错误' }}</p>
          <p class="error-message">{{ message.content }}</p>
          <el-button 
            v-if="message.retryable" 
            type="primary" 
            size="small" 
            @click="$emit('retry', message)"
          >
            重试
          </el-button>
        </div>
      </div>

      <!-- 系统消息 -->
      <div v-else-if="message.type === 'system'" class="system-content">
        <el-icon class="system-icon"><InfoFilled /></el-icon>
        <span class="system-text">{{ message.content }}</span>
      </div>

      <!-- 普通消息 -->
      <div v-else class="normal-content">
        <!-- 文件附件 -->
        <div v-if="message.attachments && message.attachments.length" class="attachments">
          <div 
            v-for="(file, index) in message.attachments" 
            :key="index" 
            class="attachment-item"
          >
            <!-- 图片附件 -->
            <div v-if="isImage(file)" class="image-attachment">
              <el-image 
                :src="file.url" 
                :alt="file.name"
                fit="cover"
                class="attachment-image"
                :preview-src-list="[file.url]"
                preview-teleported
              />
              <div class="image-info">
                <span class="image-name">{{ file.name }}</span>
                <span class="image-size">{{ formatFileSize(file.size) }}</span>
              </div>
            </div>
            
            <!-- 其他文件附件 -->
            <div v-else class="file-attachment">
              <el-icon class="file-icon"><Document /></el-icon>
              <div class="file-info">
                <span class="file-name">{{ file.name }}</span>
                <span class="file-size">{{ formatFileSize(file.size) }}</span>
              </div>
              <el-button 
                text 
                size="small" 
                @click="downloadFile(file)"
              >
                <el-icon><Download /></el-icon>
              </el-button>
            </div>
          </div>
        </div>

        <!-- 文本内容 -->
        <div v-if="message.content" class="text-content">
          <!-- Markdown渲染 -->
          <div 
            v-if="message.type === 'assistant' && isMarkdown(message.content)"
            class="markdown-content"
            v-html="renderMarkdown(message.content)"
          ></div>
          
          <!-- 普通文本 -->
          <div v-else class="plain-content">
            {{ message.content }}
          </div>
        </div>
      </div>
    </div>

    <!-- 消息状态 -->
    <div class="message-status" v-if="showStatus">
      <el-icon v-if="message.status === 'sending'" class="status-sending">
        <Loading />
      </el-icon>
      <el-icon v-else-if="message.status === 'sent'" class="status-sent">
        <Check />
      </el-icon>
      <el-icon v-else-if="message.status === 'failed'" class="status-failed">
        <Close />
      </el-icon>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { 
  UserFilled, 
  Service, 
  MoreFilled, 
  CopyDocument, 
  RefreshRight, 
  Delete,
  WarningFilled,
  InfoFilled,
  Document,
  Download,
  Loading,
  Check,
  Close
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

// Props
const props = defineProps({
  message: {
    type: Object,
    required: true
  },
  showHeader: {
    type: Boolean,
    default: true
  },
  showActions: {
    type: Boolean,
    default: true
  },
  showStatus: {
    type: Boolean,
    default: true
  }
})

// Emits
const emit = defineEmits(['retry', 'copy', 'delete'])

// 计算属性
const messageClasses = computed(() => {
  return {
    [`message-${props.message.type}`]: true,
    [`message-${props.message.status}`]: props.message.status,
    'message-with-attachments': props.message.attachments?.length > 0
  }
})

const senderName = computed(() => {
  switch (props.message.type) {
    case 'user':
      return props.message.senderName || '我'
    case 'assistant':
      return 'AI助手'
    case 'system':
      return '系统'
    default:
      return '未知'
  }
})

// 方法
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) { // 1分钟内
    return '刚刚'
  } else if (diff < 3600000) { // 1小时内
    return `${Math.floor(diff / 60000)}分钟前`
  } else if (diff < 86400000) { // 24小时内
    return `${Math.floor(diff / 3600000)}小时前`
  } else {
    return date.toLocaleDateString('zh-CN', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
}

const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const isImage = (file) => {
  return file.type?.startsWith('image/') || /\.(jpg|jpeg|png|gif|webp|svg)$/i.test(file.name)
}

const isMarkdown = (content) => {
  // 简单检测是否包含Markdown语法
  return /[#*`_\[\](){}]/.test(content) || content.includes('```')
}

const renderMarkdown = (content) => {
  try {
    const html = marked(content)
    return DOMPurify.sanitize(html)
  } catch (error) {
    console.error('Markdown渲染错误:', error)
    return content
  }
}

const handleAction = (command) => {
  switch (command) {
    case 'copy':
      copyMessage()
      break
    case 'retry':
      emit('retry', props.message)
      break
    case 'delete':
      emit('delete', props.message)
      break
  }
}

const copyMessage = async () => {
  try {
    await navigator.clipboard.writeText(props.message.content)
    ElMessage.success('消息已复制到剪贴板')
    emit('copy', props.message)
  } catch (error) {
    console.error('复制失败:', error)
    ElMessage.error('复制失败')
  }
}

const downloadFile = (file) => {
  const link = document.createElement('a')
  link.href = file.url
  link.download = file.name
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}
</script>

<style lang="scss" scoped>
.message-item {
  margin-bottom: $spacing-lg;
  
  &.message-user {
    .message-content {
      margin-left: auto;
      margin-right: 0;
      background: var(--el-color-primary);
      color: white;
      
      .text-content {
        color: white;
      }
    }
  }
  
  &.message-assistant {
    .message-content {
      background: var(--el-bg-color);
      border: 1px solid var(--el-border-color-lighter);
    }
  }
  
  &.message-system {
    .message-content {
      background: var(--el-color-info-light-9);
      border: 1px solid var(--el-color-info-light-7);
      text-align: center;
    }
  }
  
  &.message-error {
    .message-content {
      background: var(--el-color-error-light-9);
      border: 1px solid var(--el-color-error-light-7);
    }
  }
  
  &.message-thinking {
    .message-content {
      background: var(--el-bg-color);
      border: 1px solid var(--el-border-color-lighter);
    }
  }
}

.message-header {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  margin-bottom: $spacing-xs;
  
  .message-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
    
    .message-sender {
      font-size: 14px;
      font-weight: 500;
      color: var(--el-text-color-primary);
    }
    
    .message-time {
      font-size: 12px;
      color: var(--el-text-color-secondary);
    }
  }
  
  .message-actions {
    opacity: 0;
    transition: opacity 0.2s ease;
    
    .action-btn {
      padding: 4px;
      
      .el-icon {
        font-size: 14px;
      }
    }
  }
}

.message-item:hover .message-actions {
  opacity: 1;
}

.message-content {
  max-width: 70%;
  padding: $spacing-md;
  border-radius: $border-radius-base;
  word-wrap: break-word;
  position: relative;
}

.thinking-indicator {
  display: flex;
  align-items: center;
  gap: $spacing-sm;
  
  .thinking-dots {
    display: flex;
    gap: 4px;
    
    span {
      width: 6px;
      height: 6px;
      background: var(--el-color-primary);
      border-radius: 50%;
      animation: thinking 1.4s ease-in-out infinite both;
      
      &:nth-child(1) { animation-delay: -0.32s; }
      &:nth-child(2) { animation-delay: -0.16s; }
      &:nth-child(3) { animation-delay: 0s; }
    }
  }
  
  .thinking-text {
    font-size: 14px;
    color: var(--el-text-color-secondary);
  }
}

@keyframes thinking {
  0%, 80%, 100% {
    transform: scale(0);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

.error-content {
  display: flex;
  align-items: flex-start;
  gap: $spacing-sm;
  
  .error-icon {
    color: var(--el-color-error);
    font-size: 18px;
    margin-top: 2px;
  }
  
  .error-text {
    flex: 1;
    
    .error-title {
      font-weight: 500;
      color: var(--el-color-error);
      margin: 0 0 4px 0;
    }
    
    .error-message {
      color: var(--el-text-color-regular);
      margin: 0 0 $spacing-sm 0;
    }
  }
}

.system-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $spacing-xs;
  
  .system-icon {
    color: var(--el-color-info);
    font-size: 16px;
  }
  
  .system-text {
    font-size: 14px;
    color: var(--el-text-color-regular);
  }
}

.attachments {
  margin-bottom: $spacing-sm;
  
  .attachment-item {
    margin-bottom: $spacing-xs;
    
    &:last-child {
      margin-bottom: 0;
    }
  }
  
  .image-attachment {
    .attachment-image {
      max-width: 200px;
      max-height: 200px;
      border-radius: $border-radius-small;
      cursor: pointer;
    }
    
    .image-info {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 4px;
      font-size: 12px;
      color: var(--el-text-color-secondary);
    }
  }
  
  .file-attachment {
    display: flex;
    align-items: center;
    gap: $spacing-xs;
    padding: $spacing-xs;
    background: var(--el-fill-color-lighter);
    border-radius: $border-radius-small;
    
    .file-icon {
      color: var(--el-color-primary);
      font-size: 20px;
    }
    
    .file-info {
      flex: 1;
      
      .file-name {
        display: block;
        font-size: 14px;
        color: var(--el-text-color-primary);
      }
      
      .file-size {
        font-size: 12px;
        color: var(--el-text-color-secondary);
      }
    }
  }
}

.text-content {
  .markdown-content {
    :deep(h1), :deep(h2), :deep(h3), :deep(h4), :deep(h5), :deep(h6) {
      margin: $spacing-sm 0;
      color: var(--el-text-color-primary);
    }
    
    :deep(p) {
      margin: $spacing-xs 0;
      line-height: 1.6;
    }
    
    :deep(code) {
      background: var(--el-fill-color-light);
      padding: 2px 4px;
      border-radius: 3px;
      font-family: 'Consolas', 'Monaco', monospace;
      font-size: 0.9em;
    }
    
    :deep(pre) {
      background: var(--el-fill-color-light);
      padding: $spacing-sm;
      border-radius: $border-radius-small;
      overflow-x: auto;
      margin: $spacing-sm 0;
      
      code {
        background: none;
        padding: 0;
      }
    }
    
    :deep(blockquote) {
      border-left: 4px solid var(--el-color-primary);
      padding-left: $spacing-sm;
      margin: $spacing-sm 0;
      color: var(--el-text-color-secondary);
    }
    
    :deep(ul), :deep(ol) {
      padding-left: $spacing-lg;
      margin: $spacing-xs 0;
    }
    
    :deep(li) {
      margin: 4px 0;
    }
  }
  
  .plain-content {
    line-height: 1.6;
    white-space: pre-wrap;
  }
}

.message-status {
  display: flex;
  justify-content: flex-end;
  margin-top: $spacing-xs;
  
  .el-icon {
    font-size: 14px;
    
    &.status-sending {
      color: var(--el-color-primary);
      animation: spin 1s linear infinite;
    }
    
    &.status-sent {
      color: var(--el-color-success);
    }
    
    &.status-failed {
      color: var(--el-color-error);
    }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

// 响应式设计
@media (max-width: $breakpoint-md) {
  .message-content {
    max-width: 85%;
  }
  
  .attachments {
    .image-attachment {
      .attachment-image {
        max-width: 150px;
        max-height: 150px;
      }
    }
  }
}

@media (max-width: $breakpoint-sm) {
  .message-content {
    max-width: 95%;
    padding: $spacing-sm;
  }
  
  .message-header {
    .message-info {
      .message-sender {
        font-size: 13px;
      }
      
      .message-time {
        font-size: 11px;
      }
    }
  }
}
</style>