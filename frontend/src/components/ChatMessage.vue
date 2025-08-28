<template>
  <div 
    class="chat-message"
    :class="{
      'user-message': message.role === 'user',
      'assistant-message': message.role === 'assistant',
      'system-message': message.role === 'system',
      'error-message': message.error,
      'thinking': message.thinking
    }"
  >
    <!-- 消息头部 -->
    <div class="message-header">
      <div class="message-avatar">
        <el-avatar 
          v-if="message.role === 'user'"
          :src="getUserAvatar(userStore.user)"
          :size="32"
        >
          {{ formatUserName(userStore.user).charAt(0) }}
        </el-avatar>
        <div v-else-if="message.role === 'assistant'" class="ai-avatar">
          <el-icon size="20"><Service /></el-icon>
        </div>
        <div v-else class="system-avatar">
          <el-icon size="16"><InfoFilled /></el-icon>
        </div>
      </div>
      
      <div class="message-info">
        <div class="message-sender">
          <span v-if="message.role === 'user'">{{ formatUserName(userStore.user) }}</span>
          <span v-else-if="message.role === 'assistant'">AI助手</span>
          <span v-else>系统</span>
        </div>
        <div class="message-time">
          {{ formatTime(message.created_at) }}
        </div>
      </div>
      
      <div class="message-actions">
        <!-- 重试按钮 (仅错误消息) -->
        <el-tooltip v-if="message.error && canRetry" content="重试" placement="top">
          <el-button
            :icon="Refresh"
            circle
            size="small"
            @click="$emit('retry', message)"
          />
        </el-tooltip>
        
        <!-- 复制按钮 -->
        <el-tooltip v-if="message.content" content="复制" placement="top">
          <el-button
            :icon="CopyDocument"
            circle
            size="small"
            @click="copyMessage"
          />
        </el-tooltip>
        
        <!-- 删除按钮 -->
        <el-tooltip v-if="canDelete" content="删除" placement="top">
          <el-button
            :icon="Delete"
            circle
            size="small"
            @click="$emit('delete', message)"
          />
        </el-tooltip>
        
        <!-- 更多操作 -->
        <el-dropdown @command="handleCommand">
          <el-button :icon="MoreFilled" circle size="small" />
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item v-if="message.role === 'assistant'" command="regenerate">
                <el-icon><Refresh /></el-icon>
                重新生成
              </el-dropdown-item>
              <el-dropdown-item command="quote">
                <el-icon><ChatLineRound /></el-icon>
                引用回复
              </el-dropdown-item>
              <el-dropdown-item command="export" divided>
                <el-icon><Download /></el-icon>
                导出消息
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
    
    <!-- 消息内容 -->
    <div class="message-content">
      <!-- 思考状态 -->
      <div v-if="message.thinking" class="thinking-indicator">
        <div class="thinking-dots">
          <span></span>
          <span></span>
          <span></span>
        </div>
        <span class="thinking-text">AI正在思考...</span>
      </div>
      
      <!-- 错误消息 -->
      <div v-else-if="message.error" class="error-content">
        <el-icon class="error-icon"><WarningFilled /></el-icon>
        <div class="error-text">
          <div class="error-title">消息发送失败</div>
          <div class="error-message">{{ message.error }}</div>
        </div>
      </div>
      
      <!-- 正常消息内容 -->
      <div v-else class="message-body">
        <!-- 文件附件 -->
        <div v-if="message.files && message.files.length" class="message-files">
          <div
            v-for="(file, index) in message.files"
            :key="index"
            class="file-item"
            @click="previewFile(file)"
          >
            <div class="file-preview">
              <img
                v-if="isImageFile(file.name)"
                :src="file.url"
                :alt="file.name"
                class="file-image"
                @error="handleImageError"
              />
              <div v-else class="file-icon">
                <el-icon size="24"><Document /></el-icon>
              </div>
            </div>
            <div class="file-info">
              <div class="file-name">{{ file.name }}</div>
              <div class="file-size">{{ formatFileSize(file.size) }}</div>
            </div>
          </div>
        </div>
        
        <!-- 文本内容 -->
        <div v-if="message.content" class="message-text">
          <div 
            v-if="isMarkdown"
            class="markdown-content"
            v-html="renderedContent"
          ></div>
          <div v-else class="plain-content">
            {{ message.content }}
          </div>
        </div>
        
        <!-- 消息状态 -->
        <div v-if="showStatus" class="message-status">
          <el-icon v-if="message.status === 'sending'" class="status-icon sending">
            <Loading />
          </el-icon>
          <el-icon v-else-if="message.status === 'sent'" class="status-icon sent">
            <Check />
          </el-icon>
          <el-icon v-else-if="message.status === 'failed'" class="status-icon failed">
            <Close />
          </el-icon>
        </div>
      </div>
    </div>
    
    <!-- 图片预览对话框 -->
    <el-dialog
      v-model="imagePreviewVisible"
      :title="previewImage?.name"
      width="80%"
      :before-close="closeImagePreview"
      class="image-preview-dialog"
    >
      <div class="image-preview-container">
        <img
          :src="previewImage?.url"
          :alt="previewImage?.name"
          class="preview-image"
        />
      </div>
      <template #footer>
        <el-button @click="closeImagePreview">关闭</el-button>
        <el-button type="primary" @click="downloadFile(previewImage)">
          <el-icon><Download /></el-icon>
          下载
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import {
  Service, InfoFilled, Refresh, CopyDocument, Delete, MoreFilled,
  ChatLineRound, Download, WarningFilled, Document, Loading,
  Check, Close
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import { useUserStore } from '@/stores/user'
import { formatUserName, getUserAvatar } from '@/utils/auth'
import { formatRelativeTime, formatFileSize, isImageFile, copyToClipboard, downloadFile } from '@/utils'

const props = defineProps({
  message: {
    type: Object,
    required: true
  },
  canRetry: {
    type: Boolean,
    default: false
  },
  canDelete: {
    type: Boolean,
    default: false
  },
  showStatus: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['retry', 'delete', 'regenerate', 'quote', 'export'])

const userStore = useUserStore()

// 图片预览
const imagePreviewVisible = ref(false)
const previewImage = ref(null)

// 计算属性
const isMarkdown = computed(() => {
  return props.message.role === 'assistant' && 
         props.message.content &&
         (props.message.content.includes('```') || 
          props.message.content.includes('**') ||
          props.message.content.includes('*') ||
          props.message.content.includes('#'))
})

const renderedContent = computed(() => {
  if (!isMarkdown.value) return props.message.content
  
  try {
    return marked(props.message.content, {
      breaks: true,
      gfm: true
    })
  } catch (error) {
    console.error('Markdown渲染失败:', error)
    return props.message.content
  }
})

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  return formatRelativeTime(timestamp)
}

// 复制消息
const copyMessage = async () => {
  try {
    await copyToClipboard(props.message.content)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}

// 预览文件
const previewFile = (file) => {
  if (isImageFile(file.name)) {
    previewImage.value = file
    imagePreviewVisible.value = true
  } else {
    // 下载非图片文件
    downloadFile(file.url, file.name)
  }
}

// 关闭图片预览
const closeImagePreview = () => {
  imagePreviewVisible.value = false
  previewImage.value = null
}

// 处理图片加载错误
const handleImageError = (event) => {
  event.target.style.display = 'none'
  console.error('图片加载失败:', event.target.src)
}

// 处理下拉菜单命令
const handleCommand = (command) => {
  emit(command, props.message)
}
</script>

<style lang="scss" scoped>
.chat-message {
  margin-bottom: $spacing-lg;
  
  &.user-message {
    .message-header {
      flex-direction: row-reverse;
      
      .message-info {
        text-align: right;
      }
    }
    
    .message-content {
      margin-left: auto;
      margin-right: 0;
      
      .message-body {
        background: var(--chat-user-bg);
        color: var(--chat-user-color);
        border-radius: $chat-bubble-radius $chat-bubble-radius $chat-bubble-radius 4px;
      }
    }
  }
  
  &.assistant-message {
    .message-content {
      .message-body {
        background: var(--chat-assistant-bg);
        color: var(--chat-assistant-color);
        border-radius: $chat-bubble-radius $chat-bubble-radius 4px $chat-bubble-radius;
      }
    }
  }
  
  &.system-message {
    .message-content {
      margin: 0 auto;
      max-width: 400px;
      
      .message-body {
        background: var(--chat-system-bg);
        color: var(--chat-system-color);
        border-radius: $chat-bubble-radius;
        text-align: center;
        font-size: 12px;
      }
    }
  }
  
  &.error-message {
    .message-content {
      .message-body {
        background: var(--el-color-danger-light-9);
        border: 1px solid var(--el-color-danger-light-7);
        color: var(--el-color-danger);
      }
    }
  }
  
  &.thinking {
    .message-content {
      .message-body {
        background: var(--el-bg-color-page);
        border: 1px solid var(--el-border-color-lighter);
      }
    }
  }
}

.message-header {
  display: flex;
  align-items: flex-start;
  gap: $spacing-sm;
  margin-bottom: $spacing-xs;
  
  .message-avatar {
    flex-shrink: 0;
    
    .ai-avatar,
    .system-avatar {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--el-color-primary-light-9);
      color: var(--el-color-primary);
    }
    
    .system-avatar {
      background: var(--el-color-info-light-9);
      color: var(--el-color-info);
    }
  }
  
  .message-info {
    flex: 1;
    min-width: 0;
    
    .message-sender {
      font-size: 12px;
      font-weight: 500;
      color: var(--el-text-color-primary);
      margin-bottom: 2px;
    }
    
    .message-time {
      font-size: 11px;
      color: var(--el-text-color-placeholder);
    }
  }
  
  .message-actions {
    display: flex;
    gap: $spacing-xs;
    opacity: 0;
    transition: opacity 0.2s ease;
  }
}

.chat-message:hover .message-actions {
  opacity: 1;
}

.message-content {
  max-width: $chat-bubble-max-width;
  
  .thinking-indicator {
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    padding: $spacing-sm $spacing-md;
    background: var(--el-bg-color-page);
    border-radius: $chat-bubble-radius;
    
    .thinking-dots {
      display: flex;
      gap: 4px;
      
      span {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--el-color-primary);
        animation: thinking 1.4s infinite ease-in-out;
        
        &:nth-child(1) { animation-delay: -0.32s; }
        &:nth-child(2) { animation-delay: -0.16s; }
      }
    }
    
    .thinking-text {
      font-size: 12px;
      color: var(--el-text-color-secondary);
    }
  }
  
  .error-content {
    display: flex;
    align-items: flex-start;
    gap: $spacing-sm;
    padding: $spacing-sm $spacing-md;
    
    .error-icon {
      color: var(--el-color-danger);
      margin-top: 2px;
    }
    
    .error-text {
      flex: 1;
      
      .error-title {
        font-weight: 500;
        margin-bottom: 4px;
      }
      
      .error-message {
        font-size: 12px;
        opacity: 0.8;
      }
    }
  }
  
  .message-body {
    padding: $chat-message-padding;
    border-radius: $chat-bubble-radius;
    position: relative;
    
    .message-files {
      margin-bottom: $spacing-sm;
      
      .file-item {
        display: flex;
        align-items: center;
        gap: $spacing-sm;
        padding: $spacing-xs;
        border-radius: $border-radius-small;
        background: rgba(0, 0, 0, 0.05);
        margin-bottom: $spacing-xs;
        cursor: pointer;
        transition: background-color 0.2s ease;
        
        &:hover {
          background: rgba(0, 0, 0, 0.1);
        }
        
        &:last-child {
          margin-bottom: 0;
        }
        
        .file-preview {
          width: 40px;
          height: 40px;
          border-radius: $border-radius-small;
          overflow: hidden;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(255, 255, 255, 0.5);
          
          .file-image {
            width: 100%;
            height: 100%;
            object-fit: cover;
          }
          
          .file-icon {
            color: var(--el-text-color-secondary);
          }
        }
        
        .file-info {
          flex: 1;
          min-width: 0;
          
          .file-name {
            font-size: 12px;
            font-weight: 500;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
          }
          
          .file-size {
            font-size: 11px;
            opacity: 0.7;
          }
        }
      }
    }
    
    .message-text {
      .markdown-content {
        :deep(h1), :deep(h2), :deep(h3), :deep(h4), :deep(h5), :deep(h6) {
          margin: $spacing-sm 0;
          font-weight: 600;
        }
        
        :deep(p) {
          margin: $spacing-xs 0;
          line-height: 1.6;
        }
        
        :deep(code) {
          background: rgba(0, 0, 0, 0.1);
          padding: 2px 4px;
          border-radius: 3px;
          font-family: 'Consolas', 'Monaco', monospace;
          font-size: 0.9em;
        }
        
        :deep(pre) {
          background: rgba(0, 0, 0, 0.05);
          padding: $spacing-sm;
          border-radius: $border-radius-base;
          overflow-x: auto;
          margin: $spacing-sm 0;
          
          code {
            background: none;
            padding: 0;
          }
        }
        
        :deep(blockquote) {
          border-left: 3px solid var(--el-color-primary);
          padding-left: $spacing-sm;
          margin: $spacing-sm 0;
          color: var(--el-text-color-secondary);
        }
        
        :deep(ul), :deep(ol) {
          margin: $spacing-xs 0;
          padding-left: $spacing-lg;
        }
        
        :deep(li) {
          margin: 2px 0;
        }
      }
      
      .plain-content {
        line-height: 1.6;
        white-space: pre-wrap;
        word-break: break-word;
      }
    }
    
    .message-status {
      display: flex;
      justify-content: flex-end;
      margin-top: $spacing-xs;
      
      .status-icon {
        font-size: 12px;
        
        &.sending {
          color: var(--el-color-info);
          animation: spin 1s linear infinite;
        }
        
        &.sent {
          color: var(--el-color-success);
        }
        
        &.failed {
          color: var(--el-color-danger);
        }
      }
    }
  }
}

// 图片预览对话框
.image-preview-dialog {
  .image-preview-container {
    display: flex;
    justify-content: center;
    align-items: center;
    max-height: 70vh;
    
    .preview-image {
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
    }
  }
}

// 动画
@keyframes thinking {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

// 响应式设计
@media (max-width: $breakpoint-sm) {
  .message-content {
    max-width: calc(100vw - 80px);
    
    .message-body {
      padding: $spacing-sm;
      
      .message-files {
        .file-item {
          .file-preview {
            width: 32px;
            height: 32px;
          }
        }
      }
    }
  }
  
  .message-header {
    .message-actions {
      opacity: 1; // 移动端始终显示操作按钮
    }
  }
}
</style>