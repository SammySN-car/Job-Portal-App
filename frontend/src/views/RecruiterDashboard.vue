<script setup>
import AppShell from '@/components/AppShell.vue'

const links = [
  { to: '/admin', label: 'My jobs' },
  { to: '/admin/candidates', label: 'Candidates' },
  { to: '/admin/summary', label: 'Pipeline' },
]
</script>

<template>
  <AppShell :links="links"><RouterView /></AppShell>
</template>
