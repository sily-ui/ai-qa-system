<template>
  <div class="chat-input-container">
    <!-- 文件上传预览 -->
    <div v-if="uploadedFiles.length" class="file-preview-area">
      <div class="file-preview-header">
        <span>已选择文件 ({{ uploadedFiles.length }})</span>
        <el-button
          :icon="Close"
          size="small"
          circle
          @click="clearFiles"
        />
      </div>
      <div class="file-preview-list">
        <div
          v-for="(file, index) in uploadedFiles"
          :key="index"
          class="file-preview-item"
        >
          <div class="file-preview">
            <img
              v-if="isImageFile(file.name)"
              :src="file.url"
              :alt="file.name"
              class="preview-image"
            />
            <div v-else class="file-icon">
              <el-icon size="24"><Document /></el-icon>
            </div>
          </div>
          <div class="file-info">
            <div class="file-name">{{ file.name }}</div>
            <div class="file-size">{{ formatFileSize(file.size) }}</div>
          </div>
          <el-button
            :icon="Close"
            size="small"
            circle
            @click="removeFile(index)"
            class="remove-btn"
          />
        </div>
      </div>
    </div>
    
    <!-- 输入区域 -->
    <div class="input-area">
      <!-- 工具栏 -->
      <div class="input-toolbar">
        <div class="toolbar-left">
          <!-- 文件上传 -->
          <el-upload
            ref="uploadRef"
            :action="uploadAction"
            :headers="uploadHeaders"
            :before-upload="beforeUpload"
            :on-success="onUploadSuccess"
            :on-error="onUploadError"
            :show-file-list="false"
            :multiple="true"
            :accept="acceptedFileTypes"
            class="file-upload"
          >
            <el-tooltip content="上传文件" placement="top">
              <el-button
                :icon="Paperclip"
                circle
                size="small"
                :loading="uploading"
              />
            </el-tooltip>
          </el-upload>
          
          <!-- 图片上传 -->
          <el-upload
            ref="imageUploadRef"
            :action="imageUploadAction"
            :headers="uploadHeaders"
            :before-upload="beforeImageUpload"
            :on-success="onUploadSuccess"
            :on-error="onUploadError"
            :show-file-list="false"
            :multiple="true"
            :accept="imageFileTypes"
            class="image-upload"
          >
            <el-tooltip content="上传图片" placement="top">
              <el-button
                :icon="Picture"
                circle
                size="small"
                :loading="uploading"
              />
            </el-tooltip>
          </el-upload>
        </div>
        
        <div class="toolbar-right">
          <!-- 清空对话 -->
          <el-tooltip content="清空对话" placement="top">
            <el-button
              :icon="Delete"
              circle
              size="small"
              @click="clearConversation"
              :disabled="!hasMessages"
            />
          </el-tooltip>
        </div>
      </div>
      
      <!-- 输入框 -->
      <div class="input-wrapper">
        <el-input
          ref="inputRef"
          v-model="inputMessage"
          type="textarea"
          :placeholder="placeholder"
          :autosize="{ minRows: 1, maxRows: 6 }"
          resize="none"
          :disabled="disabled"
          @keydown="handleKeydown"
          @paste="handlePaste"
          class="message-input"
        />
        
        <div class="input-actions">
          <el-button
            :icon="Position"
            type="primary"
            circle
            :disabled="!canSend"
            :loading="sending"
            @click="sendMessage"
            class="send-btn"
          />
        </div>
      </div>
      
      <!-- 输入提示 -->
      <div class="input-hints">
        <div class="hint-left">
          <span v-if="inputMessage.length" class="char-count">
            {{ inputMessage.length }}/{{ maxLength }}
          </span>
        </div>
        <div class="hint-right">
          <span class="send-hint">{{ sendHint }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, watch } from 'vue'
import {
  Close, Document, Paperclip, Picture, Delete, Position
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useChatStore } from '@/stores/chat'
import { getToken } from '@/utils/auth'
import { formatFileSize, isImageFile } from '@/utils'

const props = defineProps({
  disabled: {
    type: Boolean,
    default: false
  },
  placeholder: {
    type: String,
    default: '输入消息...'
  },
  maxLength: {
    type: Number,
    default: 2000
  }
})

const emit = defineEmits(['send', 'clear'])

const chatStore = useChatStore()

// 输入相关
const inputRef = ref()
const inputMessage = ref('')
const uploading = ref(false)
const sending = ref(false)

// 文件上传相关
const uploadRef = ref()
const imageUploadRef = ref()
const uploadedFiles = ref([])

// 上传配置
const uploadAction = '/upload/file'  // 使用通用文件上传接口
const imageUploadAction = '/upload/image'  // 图片专用接口
const acceptedFileTypes = '.jpg,.jpeg,.png,.gif,.bmp,.webp,.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv,.json'
const imageFileTypes = '.jpg,.jpeg,.png,.gif,.bmp,.webp'
const uploadHeaders = computed(() => {
  const token = getToken()
  console.log('uploadHeaders计算中，token:', token ? '存在' : '不存在')
  console.log('uploadHeaders计算中，token前10位:', token ? token.substring(0, 10) : 'N/A')
  return token ? {
    'Authorization': `Bearer ${token}`
  } : {}
})

// 计算属性
const canSend = computed(() => {
  return !props.disabled && 
         !sending.value && 
         (inputMessage.value.trim() || uploadedFiles.value.length) &&
         inputMessage.value.length <= props.maxLength
})

const hasMessages = computed(() => {
  return chatStore.currentConversation?.messages?.length > 0
})

const sendHint = computed(() => {
  if (props.disabled) return '连接中...'
  if (sending.value) return '发送中...'
  return 'Enter 发送，Shift+Enter 换行'
})

// 处理键盘事件
const handleKeydown = (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    if (canSend.value) {
      sendMessage()
    }
  }
}

// 处理粘贴事件
const handlePaste = async (event) => {
  const items = event.clipboardData?.items
  if (!items) return
  
  for (const item of items) {
    if (item.type.startsWith('image/')) {
      event.preventDefault()
      const file = item.getAsFile()
      if (file) {
        await uploadFile(file)
      }
    }
  }
}

// 文件上传前检查
const beforeUpload = (file) => {
  return checkFileBeforeUpload(file, false)
}

const beforeImageUpload = (file) => {
  return checkFileBeforeUpload(file, true)
}

const checkFileBeforeUpload = (file, imageOnly = false) => {
  // 检查文件大小 (10MB)
  const maxSize = 10 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过 10MB')
    return false
  }
  
  // 检查文件类型
  if (imageOnly) {
    if (!isImageFile(file.name)) {
      ElMessage.error('只能上传图片文件')
      return false
    }
  }
  
  // 检查文件数量
  if (uploadedFiles.value.length >= 5) {
    ElMessage.error('最多只能上传 5 个文件')
    return false
  }
  
  uploading.value = true
  return true
}

// 上传成功
const onUploadSuccess = (response, file) => {
  uploading.value = false
  
  // 后端直接返回FileUploadResponse格式
  if (response.filename && response.file_url) {
    uploadedFiles.value.push({
      name: file.name,
      size: response.file_size || file.size,
      url: response.file_url,
      filename: response.filename
    })
    ElMessage.success('文件上传成功')
  } else {
    ElMessage.error('上传响应格式错误')
  }
}

// 上传失败
const onUploadError = (error) => {
  uploading.value = false
  console.error('上传失败详情:', error)
  console.log('错误状态码:', error.status)
  console.log('错误响应:', error.response)
  
  if (error.status === 401) {
    ElMessage.error('认证失败，请重新登录')
  } else {
    ElMessage.error(`文件上传失败: ${error.message || '未知错误'}`)
  }
}

// 直接上传文件
const uploadFile = async (file) => {
  const isImage = isImageFile(file.name)
  if (!checkFileBeforeUpload(file, isImage)) {
    return
  }
  
  const token = getToken()
  console.log('当前token:', token ? '存在' : '不存在')
  console.log('token长度:', token ? token.length : 0)
  
  if (!token) {
    ElMessage.error('请先登录')
    return
  }
  
  const formData = new FormData()
  formData.append('file', file)
  
  // 根据文件类型选择上传接口
  const apiUrl = isImage ? imageUploadAction : uploadAction
  
  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      },
      body: formData
    })
    
    if (response.ok) {
      const result = await response.json()
      onUploadSuccess(result, file)
    } else {
      const errorData = await response.json()
      ElMessage.error(errorData.detail || '上传失败')
      uploading.value = false
    }
  } catch (error) {
    onUploadError(error)
  }
}

// 移除文件
const removeFile = (index) => {
  uploadedFiles.value.splice(index, 1)
}

// 清空文件
const clearFiles = () => {
  uploadedFiles.value = []
}

// 发送消息
const sendMessage = async () => {
  if (!canSend.value) return
  
  const message = inputMessage.value.trim()
  const files = [...uploadedFiles.value]
  
  if (!message && !files.length) {
    ElMessage.warning('请输入消息内容或上传文件')
    return
  }
  
  sending.value = true
  
  try {
    // 构建消息数据
    const messageData = {
      content: message,
      files: files.map(file => ({
        name: file.name,
        url: file.url,
        path: file.path,
        size: file.size
      }))
    }
    
    // 清空输入
    inputMessage.value = ''
    uploadedFiles.value = []
    
    // 发送消息
    emit('send', messageData)
    
    // 聚焦输入框
    await nextTick()
    inputRef.value?.focus()
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送失败，请重试')
  } finally {
    sending.value = false
  }
}

// 清空对话
const clearConversation = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空当前对话吗？此操作不可恢复。',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    emit('clear')
  } catch (error) {
    // 用户取消
  }
}

// 聚焦输入框
const focus = () => {
  inputRef.value?.focus()
}

// 监听发送状态变化
watch(() => chatStore.sending, (newVal) => {
  sending.value = newVal
})

// 暴露方法
defineExpose({
  focus,
  clearFiles
})
</script>

<style lang="scss" scoped>
.chat-input-container {
  background: var(--el-bg-color);
  border-top: 1px solid var(--el-border-color-lighter);
}

.file-preview-area {
  border-bottom: 1px solid var(--el-border-color-lighter);
  
  .file-preview-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: $spacing-sm $spacing-md;
    background: var(--el-bg-color-page);
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }
  
  .file-preview-list {
    padding: $spacing-sm;
    max-height: 120px;
    overflow-y: auto;
    
    .file-preview-item {
      display: flex;
      align-items: center;
      gap: $spacing-sm;
      padding: $spacing-xs;
      border-radius: $border-radius-base;
      background: var(--el-bg-color);
      border: 1px solid var(--el-border-color-lighter);
      margin-bottom: $spacing-xs;
      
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
        background: var(--el-bg-color-page);
        
        .preview-image {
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
          color: var(--el-text-color-primary);
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        
        .file-size {
          font-size: 11px;
          color: var(--el-text-color-secondary);
        }
      }
      
      .remove-btn {
        flex-shrink: 0;
      }
    }
  }
}

.input-area {
  padding: $spacing-md;
  
  .input-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: $spacing-sm;
    
    .toolbar-left,
    .toolbar-right {
      display: flex;
      gap: $spacing-xs;
    }
    
    .file-upload,
    .image-upload {
      :deep(.el-upload) {
        display: inline-block;
      }
    }
  }
  
  .input-wrapper {
    display: flex;
    align-items: flex-end;
    gap: $spacing-sm;
    
    .message-input {
      flex: 1;
      
      :deep(.el-textarea__inner) {
        border-radius: $border-radius-large;
        border: 1px solid var(--el-border-color);
        padding: $spacing-sm $spacing-md;
        font-size: 14px;
        line-height: 1.5;
        resize: none;
        
        &:focus {
          border-color: var(--el-color-primary);
          box-shadow: 0 0 0 2px var(--el-color-primary-light-8);
        }
      }
    }
    
    .input-actions {
      .send-btn {
        width: 36px;
        height: 36px;
      }
    }
  }
  
  .input-hints {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: $spacing-xs;
    font-size: 11px;
    color: var(--el-text-color-placeholder);
    
    .char-count {
      &.over-limit {
        color: var(--el-color-danger);
      }
    }
  }
}

// 响应式设计
@media (max-width: $breakpoint-sm) {
  .input-area {
    padding: $spacing-sm;
    
    .input-toolbar {
      .toolbar-left,
      .toolbar-right {
        gap: $spacing-xs;
      }
    }
    
    .input-wrapper {
      .send-btn {
        width: 32px;
        height: 32px;
      }
    }
  }
  
  .file-preview-area {
    .file-preview-list {
      .file-preview-item {
        .file-preview {
          width: 32px;
          height: 32px;
        }
      }
    }
  }
}
</style>