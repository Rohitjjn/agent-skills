<script setup>
defineProps({ title: { type: String, required: true } });
</script>

<template>
  <header class="border-b border-stone-300 p-4">
    <h1 class="text-xl font-semibold text-stone-900">{{ title }}</h1>
  </header>
</template>
