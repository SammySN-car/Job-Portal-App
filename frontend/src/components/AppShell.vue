<script setup>
import { useRouter } from 'vue-router'
import { clearSession, session } from '@/session'

defineProps({ links: { type: Array, required: true } })
const role = session().role
const router = useRouter()
const logout = () => {
  clearSession()
  router.push('/')
}
</script>

<template>
  <div>
    <header class="top">
      <div class="top-inner">
        <router-link :to="links[0].to" class="brand">
          <svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" /><path d="M9 17l5 5 9-11" /></svg>
          Skillmatch
        </router-link>
        <nav class="tabs" aria-label="Main">
          <router-link v-for="l in links" :key="l.to" :to="l.to" class="tab" exact-active-class="active">{{ l.label }}</router-link>
        </nav>
        <div class="who">
          <span class="role">{{ role === 'recruiter' ? 'Recruiter' : 'Job seeker' }}</span>
          <button type="button" class="btn btn-quiet btn-sm" @click="logout">Log out</button>
        </div>
      </div>
    </header>
    <main class="main"><slot /></main>
  </div>
</template>

<style scoped>
.top { background: var(--surface); border-bottom: 1px solid var(--line); }
.top-inner { max-width: 1180px; margin: 0 auto; padding: 0 clamp(16px, 3vw, 32px); display: flex; align-items: center; gap: 24px; min-height: 64px; }
.brand { display: flex; align-items: center; gap: 10px; font-family: var(--display); font-weight: 700; font-size: 19px; letter-spacing: -.03em; color: var(--ink); text-decoration: none; }
.brand svg { width: 28px; height: 28px; }
.brand rect { fill: var(--indigo); }
.brand path { stroke: #63e0b8; stroke-width: 4; fill: none; stroke-linecap: round; stroke-linejoin: round; }
.tabs { display: flex; gap: 4px; flex: 1; }
.tab { padding: 8px 12px; border-radius: 8px; color: var(--muted); text-decoration: none; font-weight: 600; }
.tab:hover { color: var(--ink); background: var(--surface-2); }
.tab.active { color: var(--indigo); background: var(--indigo-soft); }
.who { display: flex; align-items: center; gap: 6px; }
.role { font-family: var(--mono); font-size: 12px; color: var(--muted); }
.main { max-width: 1180px; margin: 0 auto; padding: 32px clamp(16px, 3vw, 32px) 64px; min-width: 0; }
@media (max-width: 720px) {
  .top-inner { flex-wrap: wrap; gap: 0 12px; padding-top: 10px; padding-bottom: 8px; }
  .brand { flex: 1; }
  .tabs { order: 3; flex-basis: 100%; overflow-x: auto; }
  .tab { white-space: nowrap; }
  .role { display: none; }
}
</style>
