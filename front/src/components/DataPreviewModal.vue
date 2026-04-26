<script setup>
defineProps({
  open: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '数据预览'
  },
  content: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['close'])
</script>

<template>
  <div v-if="open" class="modal-backdrop" @click="emit('close')">
    <div class="modal animate-fade-in" @click.stop>
      <div class="modal-head">
        <h3 class="modal-title">{{ title }}</h3>
        <button class="modal-close" type="button" aria-label="关闭" @click="emit('close')">
          &times;
        </button>
      </div>
      <pre class="modal-content">{{ content }}</pre>
    </div>
  </div>
</template>
