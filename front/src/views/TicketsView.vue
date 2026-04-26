<script setup>
import { Check } from 'lucide-vue-next'

defineProps({
  tickets: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['complete', 'remove'])
</script>

<template>
  <div class="page-narrow animate-fade-in">
    <header class="page-header">
      <h1 class="page-title">任务工单</h1>
    </header>

    <div v-if="tickets.length === 0" class="empty-state">
      <div class="empty-icon">
        <Check :size="32" />
      </div>
      <h3 class="empty-title">当前无待办工单</h3>
      <p class="empty-desc">Agent 生成的审批工单将在此显示</p>
    </div>

    <div v-else class="tickets-list">
      <article v-for="(ticket, index) in tickets" :key="ticket.id" class="ticket-card">
        <div class="ticket-head">
          <div class="ticket-meta">
            <span class="ticket-status" :class="{ 'is-completed': ticket.status === 'completed' }">
              {{ ticket.status === 'pending' ? '待处理' : '已完成' }}
            </span>
            <span class="ticket-id">{{ ticket.id }}</span>
          </div>
          <span class="ticket-time">{{ ticket.createdAt }}</span>
        </div>
        <h3 class="ticket-title">{{ ticket.title }}</h3>
        <div class="ticket-actions">
          <button
            class="button-small-success"
            type="button"
            :disabled="ticket.status === 'completed'"
            @click="emit('complete', index)"
          >
            标记完成
          </button>
          <button class="button-small-ghost" type="button" @click="emit('remove', index)">
            删除
          </button>
        </div>
      </article>
    </div>
  </div>
</template>
