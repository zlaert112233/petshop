<script setup>
import { ref } from 'vue'
import Sidebar from './components/Sidebar.vue'
import DashboardView from './views/DashboardView.vue'
import CopilotView from './views/CopilotView.vue'
import TicketsView from './views/TicketsView.vue'
import { useTickets } from './composables/useTickets'

const activeView = ref('dashboard')
const pendingQuestion = ref('')
const { tickets, pendingCount, addTicket, markComplete, removeTicket } = useTickets()

function changeView(view) {
  activeView.value = view
}

function askCopilot(question) {
  pendingQuestion.value = ''
  activeView.value = 'copilot'
  setTimeout(() => {
    pendingQuestion.value = question
  }, 0)
}
</script>

<template>
  <div class="app-shell">
    <Sidebar :active-view="activeView" :pending-count="pendingCount" @change-view="changeView" />

    <main class="main">
      <DashboardView v-show="activeView === 'dashboard'" @ask="askCopilot" />
      <CopilotView
        v-show="activeView === 'copilot'"
        :initial-question="pendingQuestion"
        :add-ticket="addTicket"
      />
      <TicketsView
        v-show="activeView === 'tickets'"
        :tickets="tickets"
        @complete="markComplete"
        @remove="removeTicket"
      />
    </main>
  </div>
</template>
