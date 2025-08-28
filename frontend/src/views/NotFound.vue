<template>
  <div class="not-found-container">
    <div class="not-found-content">
      <!-- 404图标 -->
      <div class="error-icon">
        <svg viewBox="0 0 200 200" class="error-svg">
          <circle cx="100" cy="100" r="80" fill="none" stroke="var(--el-color-primary)" stroke-width="4" opacity="0.3"/>
          <text x="100" y="110" text-anchor="middle" class="error-text">404</text>
        </svg>
      </div>
      
      <!-- 错误信息 -->
      <div class="error-info">
        <h1 class="error-title">页面未找到</h1>
        <p class="error-description">
          抱歉，您访问的页面不存在或已被移除。
        </p>
        <p class="error-suggestion">
          请检查URL是否正确，或返回首页继续浏览。
        </p>
      </div>
      
      <!-- 操作按钮 -->
      <div class="error-actions">
        <el-button type="primary" size="large" @click="goHome">
          <el-icon><House /></el-icon>
          返回首页
        </el-button>
        <el-button size="large" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回上页
        </el-button>
        <el-button size="large" @click="refresh">
          <el-icon><Refresh /></el-icon>
          刷新页面
        </el-button>
      </div>
      
      <!-- 建议链接 -->
      <div class="suggested-links">
        <h3>您可能想要访问：</h3>
        <div class="links-grid">
          <router-link to="/chat" class="link-item">
            <el-icon><ChatDotRound /></el-icon>
            <span>开始对话</span>
          </router-link>
          <router-link to="/history" class="link-item">
            <el-icon><Clock /></el-icon>
            <span>对话历史</span>
          </router-link>
          <router-link to="/profile" class="link-item">
            <el-icon><User /></el-icon>
            <span>个人资料</span>
          </router-link>
        </div>
      </div>
    </div>
    
    <!-- 背景装饰 -->
    <div class="background-decoration">
      <div class="floating-shape shape-1"></div>
      <div class="floating-shape shape-2"></div>
      <div class="floating-shape shape-3"></div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { House, ArrowLeft, Refresh, ChatDotRound, Clock, User } from '@element-plus/icons-vue'

const router = useRouter()

// 返回首页
const goHome = () => {
  router.push('/')
}

// 返回上一页
const goBack = () => {
  if (window.history.length > 1) {
    router.go(-1)
  } else {
    goHome()
  }
}

// 刷新页面
const refresh = () => {
  window.location.reload()
}
</script>

<style lang="scss" scoped>
.not-found-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--el-bg-color-page) 0%, var(--el-color-primary-light-9) 100%);
  position: relative;
  overflow: hidden;
}

.not-found-content {
  text-align: center;
  max-width: 600px;
  padding: $spacing-xl;
  position: relative;
  z-index: 2;
}

.error-icon {
  margin-bottom: $spacing-xl;
  
  .error-svg {
    width: 200px;
    height: 200px;
    
    .error-text {
      font-size: 48px;
      font-weight: bold;
      fill: var(--el-color-primary);
      font-family: 'Arial', sans-serif;
    }
  }
}

.error-info {
  margin-bottom: $spacing-xl;
  
  .error-title {
    font-size: 32px;
    font-weight: 600;
    color: var(--el-text-color-primary);
    margin: 0 0 $spacing-lg 0;
  }
  
  .error-description {
    font-size: 18px;
    color: var(--el-text-color-regular);
    margin: 0 0 $spacing-md 0;
    line-height: 1.6;
  }
  
  .error-suggestion {
    font-size: 16px;
    color: var(--el-text-color-secondary);
    margin: 0;
    line-height: 1.6;
  }
}

.error-actions {
  display: flex;
  gap: $spacing-md;
  justify-content: center;
  margin-bottom: $spacing-xl;
  flex-wrap: wrap;
}

.suggested-links {
  h3 {
    font-size: 18px;
    font-weight: 600;
    color: var(--el-text-color-primary);
    margin: 0 0 $spacing-lg 0;
  }
  
  .links-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: $spacing-md;
    
    .link-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: $spacing-xs;
      padding: $spacing-lg;
      background: var(--el-bg-color);
      border-radius: $border-radius-base;
      border: 1px solid var(--el-border-color-lighter);
      text-decoration: none;
      color: var(--el-text-color-primary);
      transition: all 0.3s ease;
      
      &:hover {
        border-color: var(--el-color-primary);
        background: var(--el-color-primary-light-9);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      }
      
      .el-icon {
        font-size: 24px;
        color: var(--el-color-primary);
      }
      
      span {
        font-size: 14px;
        font-weight: 500;
      }
    }
  }
}

.background-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 1;
  
  .floating-shape {
    position: absolute;
    border-radius: 50%;
    background: var(--el-color-primary);
    opacity: 0.1;
    animation: float 6s ease-in-out infinite;
    
    &.shape-1 {
      width: 100px;
      height: 100px;
      top: 20%;
      left: 10%;
      animation-delay: 0s;
    }
    
    &.shape-2 {
      width: 150px;
      height: 150px;
      top: 60%;
      right: 15%;
      animation-delay: 2s;
    }
    
    &.shape-3 {
      width: 80px;
      height: 80px;
      bottom: 20%;
      left: 20%;
      animation-delay: 4s;
    }
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(180deg);
  }
}

// 响应式设计
@media (max-width: $breakpoint-md) {
  .not-found-content {
    padding: $spacing-lg;
  }
  
  .error-icon {
    .error-svg {
      width: 150px;
      height: 150px;
      
      .error-text {
        font-size: 36px;
      }
    }
  }
  
  .error-info {
    .error-title {
      font-size: 24px;
    }
    
    .error-description {
      font-size: 16px;
    }
    
    .error-suggestion {
      font-size: 14px;
    }
  }
  
  .error-actions {
    flex-direction: column;
    align-items: center;
    
    .el-button {
      width: 200px;
    }
  }
  
  .suggested-links {
    .links-grid {
      grid-template-columns: 1fr;
    }
  }
}

@media (max-width: $breakpoint-sm) {
  .not-found-content {
    padding: $spacing-md;
  }
  
  .error-icon {
    margin-bottom: $spacing-lg;
    
    .error-svg {
      width: 120px;
      height: 120px;
      
      .error-text {
        font-size: 28px;
      }
    }
  }
  
  .error-info {
    margin-bottom: $spacing-lg;
    
    .error-title {
      font-size: 20px;
    }
  }
  
  .error-actions {
    margin-bottom: $spacing-lg;
  }
}
</style>