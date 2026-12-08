<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { errorMessage } from '@/api/client'

// A stacked bar per job: in review, shortlisted, passed. Drawn in HTML, no chart library needed.
const rows = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    const { data } = await api.get('/admin/summary')
    rows.value = data.apps_per_job
  } catch (err) {
    error.value = errorMessage(err)
  }
})
const totals = computed(() => (rows.value || []).reduce((t, r) => ({ total: t.total + r.total, pending: t.pending + r.pending, shortlisted: t.shortlisted + r.shortlisted, rejected: t.rejected + r.rejected }), { total: 0, pending: 0, shortlisted: 0, rejected: 0 }))
const widest = computed(() => Math.max(1, ...(rows.value || []).map((r) => r.total)))
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Recruiter</p>
        <h1 class="page-title">Pipeline</h1>
        <p class="page-lead">Where every application for your jobs stands.</p>
      </div>
    </div>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
    <template v-if="rows">
      <dl class="tally">
        <div><dt>Applications</dt><dd>{{ totals.total }}</dd></div>
        <div><dt>In review</dt><dd style="color: var(--wait)">{{ totals.pending }}</dd></div>
        <div><dt>Shortlisted</dt><dd style="color: var(--match)">{{ totals.shortlisted }}</dd></div>
        <div><dt>Passed</dt><dd style="color: var(--no)">{{ totals.rejected }}</dd></div>
      </dl>
      <section class="panel">
        <div class="legend" aria-hidden="true"><span><i class="pending" />In review</span><span><i class="shortlisted" />Shortlisted</span><span><i class="rejected" />Passed</span></div>
        <div v-if="!rows.length" class="empty"><strong>No jobs yet</strong></div>
        <ul class="bars">
          <li v-for="r in rows" :key="r.title">
            <span class="label">{{ r.title }}</span>
            <span class="track" role="img" :aria-label="`${r.title}: ${r.pending} in review, ${r.shortlisted} shortlisted, ${r.rejected} passed`">
              <span class="seg pending" :style="{ width: `${(r.pending / widest) * 100}%` }" />
              <span class="seg shortlisted" :style="{ width: `${(r.shortlisted / widest) * 100}%` }" />
              <span class="seg rejected" :style="{ width: `${(r.rejected / widest) * 100}%` }" />
            </span>
            <span class="mono n">{{ r.total }}</span>
          </li>
        </ul>
      </section>
    </template>
  </div>
</template>

<style scoped>
.legend { display: flex; flex-wrap: wrap; gap: 16px; font-size: 13px; color: var(--muted); margin-bottom: 16px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
.bars { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
.bars li { display: grid; grid-template-columns: minmax(120px, 220px) 1fr 40px; align-items: center; gap: 14px; }
.label { font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.track { display: flex; height: 22px; background: var(--surface-2); border-radius: 6px; overflow: hidden; }
.seg { display: block; height: 100%; }
.pending { background: #e9b44c; }
.shortlisted { background: var(--match); }
.rejected { background: #d9788a; }
.n { text-align: right; }
@media (max-width: 600px) { .bars li { grid-template-columns: 1fr 40px; } .track { grid-column: 1 / -1; grid-row: 2; } }
</style>
