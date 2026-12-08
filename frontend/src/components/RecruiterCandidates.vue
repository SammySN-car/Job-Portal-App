<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import api, { errorMessage } from '@/api/client'
import { STATUS_LABEL, matchSkills, niceDate } from '@/session'
import SkillMatch from './SkillMatch.vue'

const apps = ref([])
const jobs = ref([])
const route = useRoute()
const jobFilter = ref(route.query.job ? Number(route.query.job) : '')
const status = ref('pending')
const error = ref('')
const loading = ref(true)
const busyId = ref(null)

async function load() {
  try {
    const [a, j] = await Promise.all([api.get('/user/home'), api.get('/admin/home')])
    apps.value = a.data.all_applications
    jobs.value = j.data.my_jobs
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
}
onMounted(load)

async function decide(a, to) {
  busyId.value = a.id
  error.value = ''
  try {
    await api.put(`/applications/${a.id}/status`, { status: to })
    a.status = to
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    busyId.value = null
  }
}

const inJob = computed(() => apps.value.filter((a) => !jobFilter.value || a.job_id === jobFilter.value))
const count = (s) => inJob.value.filter((a) => a.status === s).length
const shown = computed(() => {
  const score = (a) => { const m = matchSkills(a.skills_required, a.applicant_skills); return m.need.length ? m.hits.length / m.need.length : 0 }
  return inJob.value.filter((a) => a.status === status.value).sort((x, y) => score(y) - score(x))
})
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Recruiter</p>
        <h1 class="page-title">Candidates</h1>
        <p class="page-lead">Best skill match first. Shortlist or pass; you can change your mind later.</p>
      </div>
      <label class="field job-pick">
        <span class="sr-only">Job</span>
        <select v-model="jobFilter" class="select">
          <option value="">All my jobs</option>
          <option v-for="j in jobs" :key="j.id" :value="j.id">{{ j.title }} ({{ j.total_applications }})</option>
        </select>
      </label>
    </div>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>

    <div class="seg" role="group" aria-label="Status">
      <button v-for="s in ['pending', 'shortlisted', 'rejected']" :key="s" type="button" :class="{ on: status === s }" :aria-pressed="status === s" @click="status = s">
        {{ STATUS_LABEL[s] }} <span class="mono">{{ count(s) }}</span>
      </button>
    </div>

    <p v-if="loading" class="muted">Loading candidates…</p>
    <div v-else-if="!shown.length" class="panel empty"><strong>No one here</strong>{{ status === 'pending' ? 'New applications land in this list.' : '' }}</div>
    <div class="grid">
      <article v-for="a in shown" :key="a.id" class="panel person">
        <header>
          <h2 class="name">{{ a.applicant_name }}</h2>
          <p class="muted small">for <strong>{{ a.job_title }}</strong> · applied {{ niceDate(a.applied_at) }}</p>
        </header>
        <SkillMatch :required="a.skills_required" :have="a.applicant_skills" :who="a.applicant_name.split(' ')[0]" />
        <p v-if="a.cover_letter" class="note">“{{ a.cover_letter }}”</p>
        <p v-if="a.applicant_bio" class="muted small bio">{{ a.applicant_bio }}</p>
        <div class="links">
          <a :href="`mailto:${a.applicant_email}`">{{ a.applicant_email }}</a>
          <a v-if="a.applicant_resume" :href="a.applicant_resume" target="_blank" rel="noopener noreferrer">Résumé ↗</a>
        </div>
        <footer class="actions">
          <button v-if="a.status !== 'shortlisted'" class="btn btn-primary btn-sm" type="button" :disabled="busyId === a.id" @click="decide(a, 'shortlisted')">Shortlist</button>
          <button v-if="a.status !== 'rejected'" class="btn btn-secondary btn-sm" type="button" :disabled="busyId === a.id" @click="decide(a, 'rejected')">Pass</button>
          <button v-if="a.status !== 'pending'" class="btn btn-quiet btn-sm" type="button" :disabled="busyId === a.id" @click="decide(a, 'pending')">Back to review</button>
        </footer>
      </article>
    </div>
  </div>
</template>

<style scoped>
.job-pick { min-width: 240px; }
.seg { display: inline-flex; flex-wrap: wrap; gap: 4px; padding: 4px; border-radius: 12px; background: var(--surface); border: 1px solid var(--line); margin-bottom: 16px; }
.seg button { border: 0; background: none; padding: 7px 14px; border-radius: 8px; cursor: pointer; font-weight: 600; color: var(--muted); }
.seg button.on { background: var(--indigo); color: #fff; }
.seg .mono { font-size: 12px; opacity: .8; margin-left: 4px; }
.grid { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr)); }
.person { display: flex; flex-direction: column; gap: 12px; }
.name { font-family: var(--display); font-weight: 700; font-size: 18px; letter-spacing: -.02em; margin: 0; }
.small { font-size: 13px; margin: 2px 0 0; }
.note { margin: 0; font-style: italic; color: var(--muted); font-size: 14px; }
.bio { margin: 0; }
.links { display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; }
.person .actions { margin-top: auto; }
</style>
