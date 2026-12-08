<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { errorMessage } from '@/api/client'
import { daysLeft, matchSkills, niceDate, salary } from '@/session'
import SkillMatch from './SkillMatch.vue'

const jobs = ref([])
const mine = ref([]) // job ids already applied to
const skills = ref('')
const query = ref('')
const sort = ref('match')
const openId = ref(null)
const letter = ref('')
const error = ref('')
const notice = ref('')
const loading = ref(true)
const busy = ref(false)

onMounted(async () => {
  try {
    const [j, a, p] = await Promise.all([api.get('/books'), api.get('/user/home'), api.get('/me')])
    jobs.value = j.data.all_jobs
    mine.value = a.data.all_applications.map((x) => x.job_id)
    skills.value = p.data.profile.skills
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    loading.value = false
  }
})

const shown = computed(() => {
  const q = query.value.trim().toLowerCase()
  const list = jobs.value.filter((j) => !q || [j.title, j.company, j.location, j.skills_required].some((v) => String(v || '').toLowerCase().includes(q)))
  const score = (j) => { const m = matchSkills(j.skills_required, skills.value); return m.need.length ? m.hits.length / m.need.length : 0 }
  return [...list].sort((a, b) => (sort.value === 'match' ? score(b) - score(a) : a.deadline.localeCompare(b.deadline)))
})

async function apply(job) {
  busy.value = true
  error.value = ''
  try {
    await api.post('/applications', { job_id: job.id, cover_letter: letter.value })
    mine.value.push(job.id)
    notice.value = `Applied to ${job.title} at ${job.company}.`
    openId.value = null
    letter.value = ''
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Open roles</p>
        <h1 class="page-title">Jobs</h1>
        <p class="page-lead">
          <template v-if="skills">Sorted by how many of your skills each job asks for.</template>
          <template v-else>Add your skills on your <router-link to="/dashboard/profile">profile</router-link> to see which jobs fit you.</template>
        </p>
      </div>
      <div class="filters">
        <label class="sr-only" for="q">Search jobs</label>
        <input id="q" v-model="query" class="input" type="search" placeholder="Role, company, city or skill" />
        <label class="sr-only" for="s">Sort</label>
        <select id="s" v-model="sort" class="select"><option value="match">Best match</option><option value="deadline">Closing soon</option></select>
      </div>
    </div>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice notice-ok" role="status">{{ notice }} <router-link to="/dashboard/applications">Track it</router-link></p>

    <p v-if="loading" class="muted">Loading jobs…</p>
    <div v-else-if="!shown.length" class="panel empty"><strong>{{ query ? 'No jobs match that search' : 'No open jobs right now' }}</strong></div>
    <div class="list">
      <article v-for="j in shown" :key="j.id" class="panel job">
        <header class="job-head">
          <div>
            <h2 class="job-title">{{ j.title }}</h2>
            <p class="muted where">{{ j.company }} · {{ j.location }}</p>
          </div>
          <div class="facts">
            <span class="mono">{{ salary(j.salary_min, j.salary_max) }}</span>
            <span class="mono" :class="{ soon: daysLeft(j.deadline) <= 3 }">{{ daysLeft(j.deadline) === 0 ? 'Closes today' : `Closes ${niceDate(j.deadline)}` }}</span>
          </div>
        </header>
        <SkillMatch :required="j.skills_required" :have="skills" />
        <details class="desc"><summary>About the role</summary><p>{{ j.description }}</p></details>

        <div v-if="mine.includes(j.id)" class="applied"><span class="tag tag-shortlisted">Applied</span></div>
        <form v-else-if="openId === j.id" class="apply" @submit.prevent="apply(j)">
          <label class="field">
            <span class="field-label">Cover note <span class="muted">(optional)</span></span>
            <textarea v-model.trim="letter" class="textarea" rows="3" :placeholder="`Why you'd be good at ${j.title}`" />
          </label>
          <div class="actions">
            <button class="btn btn-primary" type="submit" :disabled="busy">{{ busy ? 'Sending…' : 'Send application' }}</button>
            <button class="btn btn-quiet" type="button" @click="openId = null">Cancel</button>
          </div>
        </form>
        <div v-else class="actions"><button class="btn btn-primary btn-sm" type="button" @click="openId = j.id; letter = ''">Apply</button></div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.filters { display: flex; gap: 10px; flex: 0 1 440px; }
.filters .select { max-width: 150px; }
.list { display: grid; gap: 12px; }
.job { display: grid; gap: 14px; }
.job-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; }
.job-title { font-family: var(--display); font-weight: 700; font-size: 19px; letter-spacing: -.02em; margin: 0; }
.where { margin: 2px 0 0; }
.facts { display: flex; flex-direction: column; align-items: flex-end; gap: 2px; font-size: 13px; }
.soon { color: var(--no); }
.desc summary { cursor: pointer; font-weight: 600; font-size: 14px; color: var(--indigo); }
.desc p { margin: 8px 0 0; color: var(--muted); white-space: pre-line; }
.apply { border-top: 1px solid var(--line); padding-top: 14px; display: grid; gap: 10px; }
@media (max-width: 640px) { .facts { align-items: flex-start; } .filters { flex-basis: 100%; } }
</style>
