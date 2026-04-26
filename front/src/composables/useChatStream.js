import { nextTick, reactive, ref } from 'vue'
import { marked } from 'marked'
import { openChatStream } from '../api/client'
import { escapeHtml, resolvePendingAction, stripConfirmActions } from '../utils/agentActions'

marked.setOptions({
  gfm: true,
  breaks: true
})

export function useChatStream({ addTicket }) {
  const input = ref('')
  const messages = ref([])
  const traceItems = ref([])
  const isStreaming = ref(false)

  function wait(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms))
  }

  function renderMarkdown(text) {
    const pendingAction = resolvePendingAction(text)
    const cleanText = stripConfirmActions(text)
    let html

    try {
      html = marked.parse(cleanText)
    } catch {
      html = escapeHtml(cleanText).replace(/\n/g, '<br>')
    }

    return { html, pendingAction }
  }

  function appendTrace(item) {
    traceItems.value.push({
      id: `${Date.now()}-${traceItems.value.length}`,
      ...item
    })
  }

  function quickAsk(type) {
    if (type === 'profit') {
      input.value = '帮我分析一下为什么昨天抖音渠道GMV虽然高，但是显示亏损？具体数据是多少？'
    } else if (type === 'stock') {
      input.value = '检查一下猫粮经典款的库存情况，按目前的销量还能撑几天？'
    }
    return sendMessage()
  }

  async function sendMessage(explicitMessage) {
    const message = (explicitMessage ?? input.value).trim()
    if (!message || isStreaming.value) return

    messages.value.push({
      id: `${Date.now()}-user`,
      role: 'user',
      text: message
    })

    input.value = ''
    traceItems.value = [{ id: 'reasoning', type: 'status', text: 'Agent is reasoning...' }]

    const assistantMessage = reactive({
      id: `${Date.now()}-assistant`,
      role: 'assistant',
      displayText: '',
      html: '',
      isTyping: true,
      pendingAction: null
    })
    messages.value.push(assistantMessage)

    isStreaming.value = true
    let buffer = ''
    let typewriterQueue = ''
    let typewriterRunning = false
    let typewriterPromise = Promise.resolve()

    try {
      assistantMessage.displayText = ''
      const reader = await openChatStream(message)
      const decoder = new TextDecoder()
      let pendingChunk = ''
      let streamDone = false

      async function flushTypewriter() {
        if (typewriterRunning) return

        typewriterRunning = true
        try {
          while (typewriterQueue.length > 0) {
            const nextChars = typewriterQueue.slice(0, 1)
            typewriterQueue = typewriterQueue.slice(nextChars.length)
            assistantMessage.displayText += nextChars
            await nextTick()
            if (/[0-9]/.test(nextChars)) {
              await wait(120)
              continue
            }
            if (/[0-9,.%¥￥-]/.test(nextChars)) {
              await wait(90)
            } else if (/\s/.test(nextChars)) {
              await wait(18)
            } else {
              await wait(46)
            }
          }
        } finally {
          typewriterRunning = false
        }
      }

      function enqueueToken(content) {
        typewriterQueue += content
        typewriterPromise = typewriterPromise.then(flushTypewriter)
      }

      async function drainTypewriter() {
        while (typewriterQueue.length > 0 || typewriterRunning) {
          await typewriterPromise
        }
      }

      async function processLines(lines) {
        for (const line of lines) {
          if (!line.startsWith('data: ')) continue

          const jsonStr = line.slice(6)
          if (jsonStr === '[DONE]') {
            streamDone = true
            return
          }

          try {
            const data = JSON.parse(jsonStr)

            if (data.type === 'tool_start') {
              appendTrace({
                type: 'tool',
                title: data.tool,
                body: `Params: ${JSON.stringify(data.input, null, 2)}`
              })
            } else if (data.type === 'tool_end') {
              const outputStr = JSON.stringify(data.output, null, 2)
              appendTrace({
                type: 'result',
                title: `Result (${data.tool})`,
                body: outputStr.length > 300 ? `${outputStr.slice(0, 300)}...` : outputStr
              })
            } else if (data.type === 'token') {
              buffer += data.content
              enqueueToken(data.content)
            } else if (data.type === 'error') {
              throw new Error(data.message)
            }
          } catch (error) {
            if (error instanceof SyntaxError) {
              continue
            }
            throw error
          }
        }
      }

      while (!streamDone) {
        const { value, done } = await reader.read()
        if (done) break

        pendingChunk += decoder.decode(value, { stream: true })
        const lines = pendingChunk.split('\n\n')
        pendingChunk = lines.pop() ?? ''
        await processLines(lines)
      }

      pendingChunk += decoder.decode()
      if (pendingChunk.trim()) {
        await processLines([pendingChunk])
      }

      await drainTypewriter()
      await wait(1200)
      const rendered = renderMarkdown(assistantMessage.displayText || buffer)
      assistantMessage.html = rendered.html
      assistantMessage.pendingAction = rendered.pendingAction
      assistantMessage.isTyping = false
    } catch (error) {
      appendTrace({
        type: 'error',
        title: 'Error',
        body: error.message
      })
      assistantMessage.displayText = `系统错误: ${error.message}`
      assistantMessage.html = `<span class="text-danger">${escapeHtml(assistantMessage.displayText)}</span>`
      assistantMessage.isTyping = false
      assistantMessage.pendingAction = null
    } finally {
      isStreaming.value = false
    }
  }

  async function confirmTicket(actionInfo) {
    addTicket(actionInfo)

    const message = `用户已确认，请立即创建工单。工单信息如下：
优先级: High
部门: ${actionInfo.department}
标题: ${actionInfo.title}
内容: ${actionInfo.reason}`

    await sendMessage(message)
  }

  function rejectTicket() {
    messages.value.push({
      id: `${Date.now()}-reject`,
      role: 'user',
      text: '已取消操作。'
    })
  }

  return {
    input,
    messages,
    traceItems,
    isStreaming,
    quickAsk,
    sendMessage,
    confirmTicket,
    rejectTicket
  }
}
