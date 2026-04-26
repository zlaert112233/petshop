import { computed, ref } from 'vue'

const tickets = ref([])

export function useTickets() {
  const pendingCount = computed(() => tickets.value.length)

  function addTicket(actionInfo) {
    tickets.value.push({
      id: `TICKET-${Date.now()}`,
      title: actionInfo.title,
      status: 'pending',
      createdAt: new Date().toLocaleString()
    })
  }

  function markComplete(index) {
    if (tickets.value[index]) {
      tickets.value[index].status = 'completed'
    }
  }

  function removeTicket(index) {
    tickets.value.splice(index, 1)
  }

  return {
    tickets,
    pendingCount,
    addTicket,
    markComplete,
    removeTicket
  }
}
