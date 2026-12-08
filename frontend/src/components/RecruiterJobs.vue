<script setup>
import { onMounted, ref } from 'vue'
import api, { errorMessage } from '@/api/client'
import { niceDate, salary, skillList } from '@/session'

const blank = () => ({ id: null, title: '', company: '', location: '', salary_min: '', salary_max: '', skills_required: '', deadline: '', description: '', status: 'open' })
const jobs = ref([])
const form = ref(null)
const error = ref('')
const formError = ref('')
const notice = ref('')
const busy = ref(false)
const confirmId = ref(null)

async function load() {
  try {
    const { data } = await api.get('/admin/home')
    jobs.value = data.my_jobs
  } catch (err) {
    error.value = errorMessage(err)
  }
}
onMounted(load)

function openForm(job) {
  form.value = job ? { ...blank(), ...job, salary_min: job.salary_min ?? '', salary_max: job.salary_max ?? '' } : blank()
  formError.value = ''
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
async function save() {
  busy.value = true
  formError.value = ''
  try {
    const editing = form.value.id
    if (editing) await api.put(`/admin/edit_lot/${form.value.id}`, form.value)
    else await api.post('/admin/add_lot', form.value)
    notice.value = editing ? `Saved ${form.value.title}.` : `${form.value.title} is live.`
    form.value = null
    await load()
  } catch (err) {
    formError.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}
async function setStatus(job, status) {
  try {
    await api.put(`/admin/edit_lot/${job.id}`, { ...job, status })
    await load()
  } catch (err) {
    error.value = errorMessage(err)
  }
}
async function remove(job) {
  try {
    await api.delete(`/admin/delete_lot/${job.id}`)
    notice.value = `Deleted ${job.title}.`
    confirmId.value = null
    await load()
  } catch (err) {
    error.value = err.response?.status === 409 ? `${job.title} has applications, so it can't be deleted. Close it instead.` : errorMessage(err)
    confirmId.value = null
  }
}
const today = new Date().toISOString().slice(0, 10)
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Recruiter</p>
        <h1 class="page-title">My jobs</h1>
        <p class="page-lead">Closed jobs and jobs past their deadline stop taking applications.</p>
      </div>
      <button v-if="!form" class="btn btn-primary" type="button" @click="openForm(null)">Post a job</button>
    </div>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice notice-ok" role="status">{{ notice }}</p>

    <form v-if="form" class="panel job-form" @submit.prevent="save">
      <h2 class="section-title">{{ form.id ? `Edit ${form.title}` : 'Post a job' }}</h2>
      <p v-if="formError" class="notice notice-error" role="alert">{{ formError }}</p>
      <div class="form-grid">
        <label class="field"><span class="field-label">Role</span><input v-model.trim="form.title" class="input" required /></label>
        <label class="field"><span class="field-label">Company</span><input v-model.trim="form.company" class="input" required /></label>
        <label class="field"><span class="field-label">Location</span><input v-model.trim="form.location" class="input" required placeholder="City, or Remote" /></label>
        <label class="field"><span class="field-label">Deadline</span><input v-model="form.deadline" class="input" type="date" :min="form.id ? undefined : today" required /></label>
        <label class="field"><span class="field-label">Salary from ($)</span><input v-model.number="form.salary_min" class="input" type="number" min="0" /></label>
        <label class="field"><span class="field-label">Salary to ($)</span><input v-model.number="form.salary_max" class="input" type="number" min="0" /></label>
        <label class="field wide">
          <span class="field-label">Skills required</span>
          <input v-model="form.skills_required" class="input" placeholder="Python, SQL, Docker" />
          <span class="field-hint">Comma separated. Applicants see which of these they have.</span>
        </label>
        <label class="field wide"><span class="field-label">Description</span><textarea v-model.trim="form.description" class="textarea" rows="4" required /></label>
      </div>
      <div class="actions" style="margin-top: 18px">
        <button class="btn btn-primary" type="submit" :disabled="busy">{{ busy ? 'Saving…' : form.id ? 'Save job' : 'Publish job' }}</button>
        <button class="btn btn-secondary" type="button" @click="form = null">Cancel</button>
      </div>
    </form>

    <div v-if="!jobs.length && !form" class="panel empty"><strong>No jobs posted</strong>Post one and applications arrive under Candidates.</div>
    <div class="list">
      <article v-for="j in jobs" :key="j.id" class="panel job">
        <div class="job-main">
          <div class="title-row">
            <h2 class="job-title">{{ j.title }}</h2>
            <span v-if="j.status === 'closed'" class="tag tag-closed">Closed</span>
            <span v-else-if="j.deadline < today" class="tag tag-closed">Past deadline</span>
            <span v-else class="tag tag-shortlisted">Open</span>
          </div>
          <p class="muted">{{ j.company }} · {{ j.location }} · <span class="mono">{{ salary(j.salary_min, j.salary_max) }}</span> · closes {{ niceDate(j.deadline) }}</p>
          <ul class="chips"><li v-for="s in skillList(j.skills_required)" :key="s">{{ s }}</li></ul>
        </div>
        <div class="stats">
          <router-link :to="{ path: '/admin/candidates', query: { job: j.id } }" class="count">
            <strong>{{ j.total_applications }}</strong> applied<span v-if="j.shortlisted_count"> · {{ j.shortlisted_count }} shortlisted</span>
          </router-link>
          <div class="actions">
            <button class="btn btn-secondary btn-sm" type="button" @click="openForm(j)">Edit</button>
            <button v-if="j.status === 'open'" class="btn btn-secondary btn-sm" type="button" @click="setStatus(j, 'closed')">Close</button>
            <button v-else class="btn btn-secondary btn-sm" type="button" @click="setStatus(j, 'open')">Reopen</button>
            <template v-if="confirmId === j.id">
              <button class="btn btn-primary btn-sm" type="button" @click="remove(j)">Delete</button>
              <button class="btn btn-quiet btn-sm" type="button" @click="confirmId = null">Keep</button>
            </template>
            <button v-else class="btn btn-quiet btn-sm" type="button" @click="confirmId = j.id">Delete</button>
          </div>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.job-form { margin-bottom: 16px; }
.list { display: grid; gap: 12px; }
.job { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px; }
.job-main { flex: 1 1 380px; min-width: 0; }
.title-row { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
.job-title { font-family: var(--display); font-weight: 700; font-size: 19px; letter-spacing: -.02em; margin: 0; }
.job-main > p { margin: 4px 0 10px; font-size: 14px; }
.chips { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
.chips li { font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--surface-2); color: var(--muted); }
.stats { display: flex; flex-direction: column; align-items: flex-end; justify-content: space-between; gap: 12px; }
.count { color: var(--ink); text-decoration: none; font-size: 14px; }
.count strong { font-family: var(--display); font-size: 22px; }
.count:hover { color: var(--indigo); }
@media (max-width: 640px) { .stats { align-items: flex-start; } }
</style>
