<script setup>
import AppShell from '@/components/AppShell.vue'

const links = [
  { to: '/dashboard', label: 'Jobs' },
  { to: '/dashboard/applications', label: 'Applications' },
  { to: '/dashboard/profile', label: 'Profile' },
]
</script>

<template>
  <AppShell :links="links"><RouterView /></AppShell>
</template>
