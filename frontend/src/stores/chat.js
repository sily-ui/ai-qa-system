import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'
import { useUserStore } from './user'
import { isTokenExpired } from '@/utils/auth'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const conversations = ref([])
  const currentConversation = ref(null)
  const messages = ref([])
  const loading = ref(false)
  const sending = ref(false)
  const connected = ref(false)
  const onlineUsers = ref(0)
  
  // WebSocket连接
  let socket = null
  
  // 计算属性
  const hasConversations = computed(() => conversations.value.length > 0)
  const currentMessages = computed(() => messages.value)
  const isConnected = computed(() => connected.value)

  // 获取对话列表
  const fetchConversations = async (page = 1, size = 20) => {
    loading.value = true
    try {
      const response = await api.get('/conversations', {
        params: { page, size }
      })
      conversations.value = response.data.items || []
      return response.data
    } catch (error) {
      console.error('获取对话列表失败:', error)
      ElMessage.error('获取对话列表失败')
      return { items: [], total: 0 }
    } finally {
      loading.value = false
    }
  }

  // 创建新对话
  const createConversation = async (title = '新对话', description = '') => {
    try {
      const response = await api.post('/conversations', {
        title,
        description
      })
      const newConversation = response.data
      conversations.value.unshift(newConversation)
      return newConversation
    } catch (error) {
      console.error('创建对话失败:', error)
      ElMessage.error('创建对话失败')
      throw error
    }
  }

  // 获取对话详情
  const fetchConversation = async (conversationId) => {
    loading.value = true
    try {
      const response = await api.get(`/conversations/${conversationId}`)
      currentConversation.value = response.data
      messages.value = response.data.messages || []
      return response.data
    } catch (error) {
      console.error('获取对话详情失败:', error)
      ElMessage.error('获取对话详情失败')
      throw error
    } finally {
      loading.value = false
    }
  }

  // 更新对话
  const updateConversation = async (conversationId, data) => {
    try {
      const response = await api.put(`/conversations/${conversationId}`, data)
      const updatedConversation = response.data
      
      // 更新列表中的对话
      const index = conversations.value.findIndex(c => c.id === conversationId)
      if (index !== -1) {
        conversations.value[index] = updatedConversation
      }
      
      // 更新当前对话
      if (currentConversation.value?.id === conversationId) {
        currentConversation.value = { ...currentConversation.value, ...updatedConversation }
      }
      
      return updatedConversation
    } catch (error) {
      console.error('更新对话失败:', error)
      ElMessage.error('更新对话失败')
      throw error
    }
  }

  // 删除对话
  const deleteConversation = async (conversationId) => {
    try {
      await api.delete(`/conversations/${conversationId}`)
      
      // 从列表中移除
      conversations.value = conversations.value.filter(c => c.id !== conversationId)
      
      // 如果删除的是当前对话，清空当前对话
      if (currentConversation.value?.id === conversationId) {
        currentConversation.value = null
        messages.value = []
      }
      
      ElMessage.success('对话已删除')
    } catch (error) {
      console.error('删除对话失败:', error)
      ElMessage.error('删除对话失败')
      throw error
    }
  }

  // 连接WebSocket
  const connectWebSocket = () => {
    const userStore = useUserStore()
    if (!userStore.token || socket) return
    
    // 检查token是否过期
    if (isTokenExpired()) {
      console.log('Token已过期，无法建立WebSocket连接')
      userStore.logout(false)
      return
    }

    const wsUrl = `ws://localhost:8000/ws/chat?token=${userStore.token}`
    socket = new WebSocket(wsUrl)

    socket.onopen = () => {
      connected.value = true
      console.log('WebSocket连接已建立')
    }

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        handleWebSocketMessage(data)
      } catch (error) {
        console.error('解析WebSocket消息失败:', error)
      }
    }

    socket.onclose = () => {
      connected.value = false
      console.log('WebSocket连接已关闭')
      // 尝试重连
      setTimeout(() => {
        if (!connected.value) {
          connectWebSocket()
        }
      }, 3000)
    }

    socket.onerror = (error) => {
      console.error('WebSocket错误:', error)
      connected.value = false
    }
  }

  // 处理WebSocket消息
  const handleWebSocketMessage = (data) => {
    switch (data.type) {
      case 'message':
        // 添加新消息
        messages.value.push(data.message)
        break
      case 'online_users':
        onlineUsers.value = data.count
        break
      case 'error':
        ElMessage.error(data.message)
        break
      default:
        console.log('未知消息类型:', data)
    }
  }

  // 发送消息
  const sendMessage = async (content, messageType = 'text', files = null) => {
    if (!socket || !connected.value) {
      ElMessage.error('WebSocket未连接')
      return
    }

    if (!currentConversation.value) {
      // 创建新对话
      try {
        const conversation = await createConversation()
        currentConversation.value = conversation
      } catch (error) {
        return
      }
    }

    sending.value = true
    try {
      const message = {
        type: 'chat',
        conversation_id: currentConversation.value.id,
        content,
        message_type: messageType,
        files
      }

      socket.send(JSON.stringify(message))
    } catch (error) {
      console.error('发送消息失败:', error)
      ElMessage.error('发送消息失败')
    } finally {
      sending.value = false
    }
  }

  // 断开WebSocket
  const disconnectWebSocket = () => {
    if (socket) {
      socket.close()
      socket = null
      connected.value = false
    }
  }

  // 设置当前对话
  const setCurrentConversation = (conversation) => {
    currentConversation.value = conversation
    if (conversation) {
      fetchConversation(conversation.id)
    } else {
      messages.value = []
    }
  }

  // 清空消息
  const clearMessages = () => {
    messages.value = []
  }

  // 添加消息到当前对话
  const addMessage = (message) => {
    messages.value.push(message)
  }

  return {
    // 状态
    conversations,
    currentConversation,
    messages,
    loading,
    sending,
    connected,
    onlineUsers,
    
    // 计算属性
    hasConversations,
    currentMessages,
    isConnected,
    
    // 方法
    fetchConversations,
    createConversation,
    fetchConversation,
    updateConversation,
    deleteConversation,
    connectWebSocket,
    disconnectWebSocket,
    sendMessage,
    setCurrentConversation,
    clearMessages,
    addMessage
  }
})