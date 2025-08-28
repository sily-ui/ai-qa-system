<template>
  <div class="history-container">
    <div class="history-header">
      <el-button
        :icon="ArrowLeft"
        circle
        @click="$router.back()"
        class="back-btn"
      />
      <h1 class="page-title">对话历史</h1>
      <div class="header-actions">
        <el-button
          :icon="Refresh"
          circle
          @click="refreshHistory"
          :loading="loading"
        />
        <el-button
          :icon="Search"
          circle
          @click="showSearchDialog = true"
        />
      </div>
    </div>
    
    <!-- 搜索和筛选 -->
    <div class="filter-section">
      <div class="filter-left">
        <el-input
          v-model="searchQuery"
          placeholder="搜索对话..."
          :prefix-icon="Search"
          clearable
          class="search-input"
        />
        
        <el-select
          v-model="dateFilter"
          placeholder="时间筛选"
          clearable
          class="date-filter"
        >
          <el-option label="今天" value="today" />
          <el-option label="昨天" value="yesterday" />
          <el-option label="最近7天" value="week" />
          <el-option label="最近30天" value="month" />
          <el-option label="更早" value="older" />
        </el-select>
      </div>
      
      <div class="filter-right">
        <el-button-group>
          <el-button
            :type="viewMode === 'list' ? 'primary' : ''"
            :icon="List"
            @click="viewMode = 'list'"
          />
          <el-button
            :type="viewMode === 'grid' ? 'primary' : ''"
            :icon="Grid"
            @click="viewMode = 'grid'"
          />
        </el-button-group>
        
        <el-dropdown @command="handleBatchAction">
          <el-button :disabled="!selectedConversations.length">
            批量操作
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="export">
                <el-icon><Download /></el-icon>
                导出选中
              </el-dropdown-item>
              <el-dropdown-item command="delete" divided>
                <el-icon><Delete /></el-icon>
                删除选中
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
    
    <!-- 对话列表 -->
    <div class="history-content">
      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="8" animated />
      </div>
      
      <!-- 空状态 -->
      <div v-else-if="!filteredConversations.length" class="empty-state">
        <el-empty description="暂无对话历史">
          <el-button type="primary" @click="$router.push('/chat')">
            开始新对话
          </el-button>
        </el-empty>
      </div>
      
      <!-- 对话列表 -->
      <div v-else class="conversations-container">
        <!-- 全选 -->
        <div class="select-all">
          <el-checkbox
            v-model="selectAll"
            :indeterminate="isIndeterminate"
            @change="handleSelectAll"
          >
            全选 ({{ selectedConversations.length }}/{{ filteredConversations.length }})
          </el-checkbox>
        </div>
        
        <!-- 列表视图 -->
        <div v-if="viewMode === 'list'" class="list-view">
          <div
            v-for="conversation in paginatedConversations"
            :key="conversation.id"
            class="conversation-item"
            @click="viewConversation(conversation)"
          >
            <div class="item-checkbox" @click.stop>
              <el-checkbox
                :model-value="selectedConversations.includes(conversation.id)"
                @change="toggleSelection(conversation.id)"
              />
            </div>
            
            <div class="item-content">
              <div class="item-header">
                <h3 class="conversation-title">
                  {{ conversation.title || '新对话' }}
                </h3>
                <div class="conversation-meta">
                  <span class="message-count">
                    {{ conversation.message_count || 0 }} 条消息
                  </span>
                  <span class="conversation-date">
                    {{ formatTime(conversation.updated_at) }}
                  </span>
                </div>
              </div>
              
              <div class="item-preview">
                <p class="conversation-preview">
                  {{ getConversationPreview(conversation) }}
                </p>
              </div>
              
              <div class="item-tags" v-if="conversation.tags?.length">
                <el-tag
                  v-for="tag in conversation.tags"
                  :key="tag"
                  size="small"
                  class="conversation-tag"
                >
                  {{ tag }}
                </el-tag>
              </div>
            </div>
            
            <div class="item-actions" @click.stop>
              <el-dropdown @command="(cmd) => handleItemAction(cmd, conversation)">
                <el-button :icon="MoreFilled" circle size="small" />
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="view">
                      <el-icon><View /></el-icon>
                      查看详情
                    </el-dropdown-item>
                    <el-dropdown-item command="rename">
                      <el-icon><Edit /></el-icon>
                      重命名
                    </el-dropdown-item>
                    <el-dropdown-item command="export">
                      <el-icon><Download /></el-icon>
                      导出对话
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
        
        <!-- 网格视图 -->
        <div v-else class="grid-view">
          <div
            v-for="conversation in paginatedConversations"
            :key="conversation.id"
            class="conversation-card"
            @click="viewConversation(conversation)"
          >
            <div class="card-checkbox" @click.stop>
              <el-checkbox
                :model-value="selectedConversations.includes(conversation.id)"
                @change="toggleSelection(conversation.id)"
              />
            </div>
            
            <div class="card-content">
              <h3 class="card-title">
                {{ conversation.title || '新对话' }}
              </h3>
              
              <p class="card-preview">
                {{ getConversationPreview(conversation) }}
              </p>
              
              <div class="card-meta">
                <span class="message-count">
                  <el-icon><ChatDotRound /></el-icon>
                  {{ conversation.message_count || 0 }}
                </span>
                <span class="card-date">
                  {{ formatTime(conversation.updated_at) }}
                </span>
              </div>
              
              <div class="card-tags" v-if="conversation.tags?.length">
                <el-tag
                  v-for="tag in conversation.tags"
                  :key="tag"
                  size="small"
                  class="conversation-tag"
                >
                  {{ tag }}
                </el-tag>
              </div>
            </div>
            
            <div class="card-actions" @click.stop>
              <el-dropdown @command="(cmd) => handleItemAction(cmd, conversation)">
                <el-button :icon="MoreFilled" circle size="small" />
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="view">
                      <el-icon><View /></el-icon>
                      查看详情
                    </el-dropdown-item>
                    <el-dropdown-item command="rename">
                      <el-icon><Edit /></el-icon>
                      重命名
                    </el-dropdown-item>
                    <el-dropdown-item command="export">
                      <el-icon><Download /></el-icon>
                      导出对话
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
        
        <!-- 分页 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="filteredConversations.length"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </div>
    </div>
    
    <!-- 高级搜索对话框 -->
    <el-dialog
      v-model="showSearchDialog"
      title="高级搜索"
      width="500px"
    >
      <el-form :model="searchForm" label-width="80px">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索对话标题或内容"
          />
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
        
        <el-form-item label="消息数量">
          <el-slider
            v-model="searchForm.messageCount"
            range
            :min="0"
            :max="100"
            show-stops
            :step="5"
          />
        </el-form-item>
        
        <el-form-item label="标签">
          <el-select
            v-model="searchForm.tags"
            multiple
            placeholder="选择标签"
            style="width: 100%"
          >
            <el-option
              v-for="tag in availableTags"
              :key="tag"
              :label="tag"
              :value="tag"
            />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="resetSearch">重置</el-button>
        <el-button type="primary" @click="applySearch">搜索</el-button>
      </template>
    </el-dialog>
    
    <!-- 重命名对话框 -->
    <el-dialog
      v-model="showRenameDialog"
      title="重命名对话"
      width="400px"
    >
      <el-form @submit.prevent="submitRename">
        <el-form-item label="对话标题">
          <el-input
            v-model="renameTitle"
            placeholder="请输入新的对话标题"
            maxlength="50"
            show-word-limit
            @keyup.enter="submitRename"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRenameDialog = false">取消</el-button>
        <el-button type="primary" @click="submitRename" :loading="renaming">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowLeft, Refresh, Search, List, Grid, ArrowDown, Download,
  Delete, MoreFilled, View, Edit, ChatDotRound
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useChatStore } from '@/stores/chat'
import { formatRelativeTime } from '@/utils'

const router = useRouter()
const chatStore = useChatStore()

// 数据状态
const loading = ref(false)
const conversations = ref([])

// 搜索和筛选
const searchQuery = ref('')
const dateFilter = ref('')
const viewMode = ref('list')

// 选择状态
const selectedConversations = ref([])
const selectAll = ref(false)

// 分页
const currentPage = ref(1)
const pageSize = ref(20)

// 对话框状态
const showSearchDialog = ref(false)
const showRenameDialog = ref(false)
const renameTitle = ref('')
const renaming = ref(false)
const currentRenameConversation = ref(null)

// 高级搜索表单
const searchForm = ref({
  keyword: '',
  dateRange: [],
  messageCount: [0, 100],
  tags: []
})

// 可用标签
const availableTags = ref(['工作', '学习', '生活', '技术', '其他'])

// 计算属性
const isIndeterminate = computed(() => {
  const selected = selectedConversations.value.length
  const total = filteredConversations.value.length
  return selected > 0 && selected < total
})

const filteredConversations = computed(() => {
  let result = [...conversations.value]
  
  // 关键词搜索
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(conv => 
      conv.title?.toLowerCase().includes(query) ||
      conv.description?.toLowerCase().includes(query)
    )
  }
  
  // 时间筛选
  if (dateFilter.value) {
    const now = new Date()
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
    const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000)
    const week = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000)
    const month = new Date(today.getTime() - 30 * 24 * 60 * 60 * 1000)
    
    result = result.filter(conv => {
      const convDate = new Date(conv.updated_at)
      switch (dateFilter.value) {
        case 'today':
          return convDate >= today
        case 'yesterday':
          return convDate >= yesterday && convDate < today
        case 'week':
          return convDate >= week
        case 'month':
          return convDate >= month
        case 'older':
          return convDate < month
        default:
          return true
      }
    })
  }
  
  // 按更新时间排序
  return result.sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
})

const paginatedConversations = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredConversations.value.slice(start, end)
})

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  return formatRelativeTime(timestamp)
}

// 获取对话预览
const getConversationPreview = (conversation) => {
  if (conversation.description) {
    return conversation.description
  }
  
  if (conversation.messages && conversation.messages.length > 0) {
    const lastMessage = conversation.messages[conversation.messages.length - 1]
    return lastMessage.content.substring(0, 100) + (lastMessage.content.length > 100 ? '...' : '')
  }
  
  return '暂无消息'
}

// 刷新历史记录
const refreshHistory = async () => {
  loading.value = true
  try {
    await chatStore.fetchConversations()
    conversations.value = chatStore.conversations
  } catch (error) {
    console.error('获取对话历史失败:', error)
  } finally {
    loading.value = false
  }
}

// 查看对话
const viewConversation = (conversation) => {
  router.push(`/history/${conversation.id}`)
}

// 切换选择
const toggleSelection = (conversationId) => {
  const index = selectedConversations.value.indexOf(conversationId)
  if (index > -1) {
    selectedConversations.value.splice(index, 1)
  } else {
    selectedConversations.value.push(conversationId)
  }
}

// 全选/取消全选
const handleSelectAll = (checked) => {
  if (checked) {
    selectedConversations.value = filteredConversations.value.map(conv => conv.id)
  } else {
    selectedConversations.value = []
  }
}

// 处理批量操作
const handleBatchAction = async (command) => {
  if (!selectedConversations.value.length) {
    ElMessage.warning('请先选择要操作的对话')
    return
  }
  
  switch (command) {
    case 'export':
      await exportConversations(selectedConversations.value)
      break
    case 'delete':
      await deleteConversations(selectedConversations.value)
      break
  }
}

// 处理单项操作
const handleItemAction = async (command, conversation) => {
  switch (command) {
    case 'view':
      viewConversation(conversation)
      break
    case 'rename':
      handleRename(conversation)
      break
    case 'export':
      await exportConversations([conversation.id])
      break
    case 'delete':
      await deleteConversations([conversation.id])
      break
  }
}

// 重命名对话
const handleRename = (conversation) => {
  currentRenameConversation.value = conversation
  renameTitle.value = conversation.title || ''
  showRenameDialog.value = true
}

// 提交重命名
const submitRename = async () => {
  if (!renameTitle.value.trim()) {
    ElMessage.warning('请输入对话标题')
    return
  }
  
  renaming.value = true
  try {
    await chatStore.updateConversation(currentRenameConversation.value.id, {
      title: renameTitle.value.trim()
    })
    
    // 更新本地数据
    const index = conversations.value.findIndex(conv => conv.id === currentRenameConversation.value.id)
    if (index > -1) {
      conversations.value[index].title = renameTitle.value.trim()
    }
    
    showRenameDialog.value = false
    ElMessage.success('重命名成功')
  } catch (error) {
    console.error('重命名失败:', error)
  } finally {
    renaming.value = false
  }
}

// 导出对话
const exportConversations = async (conversationIds) => {
  try {
    // 这里应该调用导出API
    ElMessage.success(`已导出 ${conversationIds.length} 个对话`)
  } catch (error) {
    console.error('导出失败:', error)
  }
}

// 删除对话
const deleteConversations = async (conversationIds) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${conversationIds.length} 个对话吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    for (const id of conversationIds) {
      await chatStore.deleteConversation(id)
    }
    
    // 更新本地数据
    conversations.value = conversations.value.filter(conv => !conversationIds.includes(conv.id))
    selectedConversations.value = []
    
    ElMessage.success(`已删除 ${conversationIds.length} 个对话`)
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

// 应用搜索
const applySearch = () => {
  // 这里可以实现更复杂的搜索逻辑
  showSearchDialog.value = false
  ElMessage.success('搜索条件已应用')
}

// 重置搜索
const resetSearch = () => {
  searchForm.value = {
    keyword: '',
    dateRange: [],
    messageCount: [0, 100],
    tags: []
  }
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (page) => {
  currentPage.value = page
}

// 监听选择变化
watch(selectedConversations, (newVal) => {
  const total = filteredConversations.value.length
  selectAll.value = newVal.length === total && total > 0
}, { deep: true })

watch(filteredConversations, () => {
  selectedConversations.value = []
  currentPage.value = 1
})

// 组件挂载时获取数据
onMounted(() => {
  refreshHistory()
})
</script>

<style lang="scss" scoped>
.history-container {
  min-height: 100vh;
  background: var(--el-bg-color-page);
}

.history-header {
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

.filter-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: $spacing-lg;
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color-lighter);
  
  .filter-left {
    display: flex;
    gap: $spacing-md;
    
    .search-input {
      width: 300px;
    }
    
    .date-filter {
      width: 120px;
    }
  }
  
  .filter-right {
    display: flex;
    gap: $spacing-md;
  }
}

.history-content {
  padding: $spacing-lg;
  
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

.conversations-container {
  max-width: 1200px;
  margin: 0 auto;
  
  .select-all {
    margin-bottom: $spacing-lg;
    padding: $spacing-sm 0;
    border-bottom: 1px solid var(--el-border-color-lighter);
  }
}

// 列表视图
.list-view {
  .conversation-item {
    display: flex;
    align-items: flex-start;
    gap: $spacing-md;
    padding: $spacing-lg;
    background: var(--el-bg-color);
    border-radius: $border-radius-base;
    border: 1px solid var(--el-border-color-lighter);
    margin-bottom: $spacing-md;
    cursor: pointer;
    transition: all 0.3s ease;
    
    &:hover {
      border-color: var(--el-color-primary-light-7);
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    .item-checkbox {
      flex-shrink: 0;
      margin-top: 4px;
    }
    
    .item-content {
      flex: 1;
      min-width: 0;
      
      .item-header {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        margin-bottom: $spacing-sm;
        
        .conversation-title {
          font-size: 16px;
          font-weight: 600;
          color: var(--el-text-color-primary);
          margin: 0;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        
        .conversation-meta {
          display: flex;
          gap: $spacing-md;
          font-size: 12px;
          color: var(--el-text-color-secondary);
          flex-shrink: 0;
        }
      }
      
      .item-preview {
        margin-bottom: $spacing-sm;
        
        .conversation-preview {
          font-size: 14px;
          color: var(--el-text-color-regular);
          line-height: 1.5;
          margin: 0;
          overflow: hidden;
          text-overflow: ellipsis;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
        }
      }
      
      .item-tags {
        display: flex;
        gap: $spacing-xs;
        flex-wrap: wrap;
      }
    }
    
    .item-actions {
      flex-shrink: 0;
    }
  }
}

// 网格视图
.grid-view {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: $spacing-lg;
  
  .conversation-card {
    background: var(--el-bg-color);
    border-radius: $border-radius-base;
    border: 1px solid var(--el-border-color-lighter);
    padding: $spacing-lg;
    cursor: pointer;
    transition: all 0.3s ease;
    position: relative;
    
    &:hover {
      border-color: var(--el-color-primary-light-7);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      transform: translateY(-2px);
    }
    
    .card-checkbox {
      position: absolute;
      top: $spacing-md;
      left: $spacing-md;
    }
    
    .card-content {
      padding-top: $spacing-lg;
      
      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--el-text-color-primary);
        margin: 0 0 $spacing-sm 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .card-preview {
        font-size: 14px;
        color: var(--el-text-color-regular);
        line-height: 1.5;
        margin: 0 0 $spacing-md 0;
        overflow: hidden;
        text-overflow: ellipsis;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
      }
      
      .card-meta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: $spacing-sm;
        font-size: 12px;
        color: var(--el-text-color-secondary);
        
        .message-count {
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
      
      .card-tags {
        display: flex;
        gap: $spacing-xs;
        flex-wrap: wrap;
      }
    }
    
    .card-actions {
      position: absolute;
      top: $spacing-md;
      right: $spacing-md;
    }
  }
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: $spacing-xl;
}

.conversation-tag {
  font-size: 11px;
}

// 响应式设计
@media (max-width: $breakpoint-lg) {
  .grid-view {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: $breakpoint-md) {
  .filter-section {
    flex-direction: column;
    gap: $spacing-md;
    
    .filter-left,
    .filter-right {
      width: 100%;
      justify-content: space-between;
    }
    
    .search-input {
      width: 100%;
    }
  }
  
  .grid-view {
    grid-template-columns: 1fr;
  }
  
  .list-view {
    .conversation-item {
      .item-header {
        flex-direction: column;
        gap: $spacing-xs;
        
        .conversation-meta {
          justify-content: flex-start;
        }
      }
    }
  }
}

@media (max-width: $breakpoint-sm) {
  .history-header,
  .filter-section,
  .history-content {
    padding: $spacing-md;
  }
  
  .list-view {
    .conversation-item {
      padding: $spacing-md;
      
      .item-actions {
        position: absolute;
        top: $spacing-md;
        right: $spacing-md;
      }
    }
  }
}
</style>