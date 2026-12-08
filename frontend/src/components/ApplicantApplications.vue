<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { errorMessage } from '@/api/client'
import { STATUS_LABEL, niceDate } from '@/session'

const apps = ref([])
const error = ref('')
const loading = ref(true)
const exportState = ref('idle')
const exportUrl = ref('')

onMounted(async () => {
  try {
    const { data } = await api.get('/user/home')
    apps.value = data.all_applications
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
})

async function exportCsv() {
  exportState.value = 'working'
  try {
    const { data } = await api.get('/user/export_csv')
    const res = await api.get(`/user/export_csv/${data.file_name}`, { responseType: 'blob' })
    exportUrl.value = URL.createObjectURL(res.data)
    exportState.value = 'ready'
  } catch {
    exportState.value = 'failed'
  }
}
const counts = computed(() => ['pending', 'shortlisted', 'rejected'].map((s) => ({ s, n: apps.value.filter((a) => a.status === s).length })))
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Your applications</p>
        <h1 class="page-title">Applications</h1>
      </div>
      <button v-if="exportState !== 'ready'" class="btn btn-secondary" type="button" :disabled="exportState === 'working' || !apps.length" @click="exportCsv">
        {{ exportState === 'working' ? 'Preparing CSV…' : 'Export (CSV)' }}
      </button>
      <a v-else :href="exportUrl" download="applications.csv" class="btn btn-primary">Download CSV</a>
    </div>
    <p v-if="exportState === 'failed'" class="notice notice-error">The export failed. Try again.</p>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>

    <dl v-if="apps.length" class="tally">
      <div v-for="c in counts" :key="c.s"><dt>{{ STATUS_LABEL[c.s] }}</dt><dd>{{ c.n }}</dd></div>
    </dl>

    <p v-if="loading" class="muted">Loading applications…</p>
    <div v-else-if="!apps.length" class="panel empty">
      <strong>You haven't applied yet</strong>
      <router-link to="/dashboard" class="btn btn-primary" style="margin-top: 12px">Browse jobs</router-link>
    </div>
    <ol v-else class="timeline">
      <li v-for="a in apps" :key="a.id" class="panel item" :class="a.status">
        <div class="main">
          <h2 class="title">{{ a.job_title }}</h2>
          <p class="muted">{{ a.company }}<template v-if="a.location"> · {{ a.location }}</template></p>
          <p v-if="a.cover_letter" class="note">“{{ a.cover_letter }}”</p>
        </div>
        <div class="side">
          <span class="tag" :class="`tag-${a.status}`">{{ STATUS_LABEL[a.status] }}</span>
          <span class="mono muted small">Applied {{ niceDate(a.applied_at) }}</span>
        </div>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.timeline { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
.item { display: flex; justify-content: space-between; gap: 16px; border-left: 4px solid var(--wait); }
.item.shortlisted { border-left-color: var(--match); }
.item.rejected { border-left-color: var(--no); }
.title { font-family: var(--display); font-weight: 700; font-size: 17px; letter-spacing: -.02em; margin: 0; }
.main p { margin: 2px 0 0; }
.note { font-size: 14px; color: var(--muted); margin-top: 8px !important; font-style: italic; }
.side { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }
.small { font-size: 12px; }
@media (max-width: 600px) { .item { flex-direction: column; } .side { align-items: flex-start; } }
</style>
