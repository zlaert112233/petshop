<script setup>
import { nextTick, ref, watch } from 'vue'
import { Send } from 'lucide-vue-next'
import ConfirmActionCard from '../components/ConfirmActionCard.vue'
import { useChatStream } from '../composables/useChatStream'

const props = defineProps({
  initialQuestion: {
    type: String,
    default: ''
  },
  addTicket: {
    type: Function,
    required: true
  }
})

const chatHistory = ref(null)
const tracePanel = ref(null)
const {
  input,
  messages,
  traceItems,
  isStreaming,
  quickAsk,
  sendMessage,
  confirmTicket,
  rejectTicket
} = useChatStream({ addTicket: props.addTicket })

watch(
  () => props.initialQuestion,
  async (question) => {
    if (!question) return
    input.value = question
    await nextTick()
    await sendMessage()
  },
  { immediate: true }
)

watch(
  messages,
  async () => {
    await nextTick()
    if (chatHistory.value) {
      chatHistory.value.scrollTop = chatHistory.value.scrollHeight
    }
  },
  { deep: true }
)

watch(
  traceItems,
  async () => {
    await nextTick()
    if (tracePanel.value) {
      tracePanel.value.scrollTop = tracePanel.value.scrollHeight
    }
  },
  { deep: true }
)

function handleEnter(event) {
  if (!event.shiftKey) {
    event.preventDefault()
    sendMessage()
  }
}

async function handleConfirm(message, action) {
  message.pendingAction = null
  await confirmTicket(action)
}

function handleReject(message) {
  message.pendingAction = null
  rejectTicket()
}
</script>

<template>
  <div class="copilot">
    <div class="copilot-layout">
      <div class="chat-area">
        <div ref="chatHistory" class="chat-history">
          <div v-if="messages.length === 0" class="chat-empty">
            <h2>FinMatrix 财务分析 Agent</h2>
            <p>输入问题，或点击下方快捷按钮开始分析。</p>
          </div>
          <div
            v-for="message in messages"
            :key="message.id"
            class="message-row animate-fade-in"
            :class="{ 'is-user': message.role === 'user' }"
          >
            <template v-if="message.role === 'assistant'">
              <div class="message-avatar">AI</div>
              <div class="bubble bubble-ai ai-content">
                <div v-if="message.isTyping" class="streaming-text">{{ message.displayText }}</div>
                <div v-else class="streaming-markdown" v-html="message.html"></div>
                <ConfirmActionCard
                  v-if="!message.isTyping && message.pendingAction"
                  :action="message.pendingAction"
                  @confirm="(action) => handleConfirm(message, action)"
                  @reject="handleReject(message)"
                />
              </div>
            </template>
            <template v-else>
              <div class="bubble bubble-user">{{ message.text }}</div>
              <div class="message-avatar message-avatar-user">ME</div>
            </template>
          </div>
        </div>

        <div class="quick-actions">
          <button class="pill pill-danger" type="button" :disabled="isStreaming" @click="quickAsk('profit')">
            分析抖音亏损原因
          </button>
          <button class="pill pill-warning" type="button" :disabled="isStreaming" @click="quickAsk('stock')">
            检查库存周转
          </button>
        </div>

        <div class="chat-input-wrap">
          <div class="chat-input-inner">
            <input
              v-model="input"
              class="chat-input"
              type="text"
              placeholder="输入您的问题..."
              :disabled="isStreaming"
              @keydown.enter="handleEnter"
            />
            <button class="send-button" type="button" :disabled="isStreaming" @click="sendMessage()">
              <Send :size="16" />
            </button>
          </div>
        </div>
      </div>

      <aside class="trace-panel">
        <div class="trace-title">Thinking Process</div>
        <div ref="tracePanel" class="thinking-log">
          <div v-if="traceItems.length === 0" class="log-placeholder">Waiting for input...</div>
          <div
            v-for="item in traceItems"
            :key="item.id"
            class="log-item"
            :class="{
              'log-tool': item.type === 'tool',
              'log-result': item.type === 'result'
            }"
          >
            <template v-if="item.type === 'status'">
              <div class="animate-pulse">{{ item.text }}</div>
            </template>
            <template v-else>
              <div :class="item.type === 'tool' ? 'log-name-tool' : 'log-name-result'">
                {{ item.title }}
              </div>
              <div class="log-body">{{ item.body }}</div>
            </template>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>
