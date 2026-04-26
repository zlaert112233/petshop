<script setup>
defineProps({
  action: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['confirm', 'reject'])
</script>

<template>
  <div class="confirm-card">
    <div class="confirm-title">
      <span>Agent 建议执行以下操作</span>
    </div>
    <div class="confirm-body">
      <div><span class="confirm-label">部门：</span>{{ action.department }}</div>
      <div><span class="confirm-label">标题：</span>{{ action.title }}</div>
      <div><span class="confirm-label">原因：</span>{{ action.reason }}</div>
    </div>
    <div class="confirm-actions">
      <button class="button-primary" type="button" @click="emit('confirm', action)">
        确认发送
      </button>
      <button class="button-secondary" type="button" @click="emit('reject')">
        暂不处理
      </button>
    </div>
  </div>
</template>
