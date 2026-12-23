<script setup>
import AppHeader from "./components/AppHeader.vue";
</script>

<template>
  <AppHeader title="Ledger" />
  <main class="mx-auto max-w-2xl p-4">
    <router-view />
  </main>
</template>
