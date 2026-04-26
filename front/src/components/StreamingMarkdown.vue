<script setup>
import { watch } from 'vue'
import { Incremark, useIncremark } from '@incremark/vue'
import '@incremark/vue/style.css'
import IncremarkBlockquoteRenderer from './IncremarkBlockquoteRenderer.vue'

const props = defineProps({
  text: {
    type: String,
    default: ''
  },
  isTyping: {
    type: Boolean,
    default: false
  }
})

const incremarkOptions = {
  gfm: true
}

const componentMap = {
  blockquote: IncremarkBlockquoteRenderer
}

const { blocks, append, finalize, reset } = useIncremark(incremarkOptions)

let appendedLength = 0
let finalized = false

function syncMarkdown(text) {
  if (text.length < appendedLength) {
    reset()
    appendedLength = 0
    finalized = false
  }

  const nextText = text.slice(appendedLength)
  if (nextText) {
    append(nextText)
    appendedLength = text.length
    finalized = false
  }

  if (!props.isTyping && !finalized) {
    finalize()
    finalized = true
  }
}

watch(
  () => props.text,
  (text) => syncMarkdown(text),
  { immediate: true }
)

watch(
  () => props.isTyping,
  () => syncMarkdown(props.text)
)
</script>

<template>
  <div class="streaming-markdown" :class="{ 'is-typing': isTyping }">
    <Incremark :blocks="blocks" :components="componentMap" />
  </div>
</template>
