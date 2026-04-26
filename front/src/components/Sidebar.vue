<script setup>
import { BarChart3, CheckSquare, MessageCircle } from 'lucide-vue-next'

defineProps({
  activeView: {
    type: String,
    required: true
  },
  pendingCount: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['change-view'])

const navItems = [
  { key: 'dashboard', label: '经营驾驶舱', icon: BarChart3 },
  { key: 'copilot', label: '智能归因', icon: MessageCircle },
  { key: 'tickets', label: '任务工单', icon: CheckSquare }
]
</script>

<template>
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-mark">F</div>
      <span class="brand-name">FinMatrix</span>
    </div>

    <nav class="nav">
      <button
        v-for="item in navItems"
        :key="item.key"
        class="nav-button"
        :class="{ 'is-active': activeView === item.key }"
        type="button"
        @click="emit('change-view', item.key)"
      >
        <component :is="item.icon" />
        <span>{{ item.label }}</span>
        <span v-if="item.key === 'tickets' && pendingCount > 0" class="badge">
          {{ pendingCount }}
        </span>
      </button>
    </nav>

    <div class="profile">
      <div class="profile-inner">
        <div class="avatar">CFO</div>
        <div class="profile-text">
          <p class="profile-title">CFO</p>
          <p class="profile-subtitle">财务决策中心</p>
        </div>
      </div>
    </div>
  </aside>
</template>
