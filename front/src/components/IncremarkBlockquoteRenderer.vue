<script setup>
import { IncremarkRenderer } from '@incremark/vue'

defineProps({
  node: {
    type: Object,
    required: true
  }
})
</script>

<template>
  <blockquote class="incremark-blockquote">
    <IncremarkRenderer
      v-for="(child, index) in node.children"
      :key="index"
      :node="child"
    />
  </blockquote>
</template>
