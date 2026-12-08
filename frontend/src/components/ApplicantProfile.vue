<script setup>
import { computed, onMounted, ref } from 'vue'
import api, { errorMessage } from '@/api/client'
import { skillList } from '@/session'

const form = ref(null)
const email = ref('')
const error = ref('')
const saved = ref(false)
const busy = ref(false)

onMounted(async () => {
  try {
    const { data } = await api.get('/me')
    const p = data.profile
    form.value = { full_name: p.full_name, skills: p.skills, bio: p.bio, resume_link: p.resume_link }
    email.value = p.email_id
  } catch (err) {
    error.value = errorMessage(err)
  }
})

async function save() {
  busy.value = true
  saved.value = false
  error.value = ''
  try {
    await api.put('/me', form.value)
    saved.value = true
  } catch (err) {
    error.value = errorMessage(err)
  } finally {
    busy.value = false
  }
}
const chips = computed(() => skillList(form.value?.skills))
</script>

<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">{{ email }}</p>
        <h1 class="page-title">Profile</h1>
        <p class="page-lead">Recruiters see this with every application. Jobs are matched against your skills.</p>
      </div>
    </div>
    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
    <form v-if="form" class="panel profile stack-form" @submit.prevent="save">
      <p v-if="saved" class="notice notice-ok" role="status">Profile saved.</p>
      <label class="field"><span class="field-label">Full name</span><input v-model.trim="form.full_name" class="input" required /></label>
      <label class="field">
        <span class="field-label">Skills</span>
        <input v-model="form.skills" class="input" placeholder="Python, SQL, Vue" />
        <span class="field-hint">Separate with commas.</span>
      </label>
      <ul v-if="chips.length" class="chips" aria-label="Your skills"><li v-for="s in chips" :key="s">{{ s }}</li></ul>
      <label class="field"><span class="field-label">About you</span><textarea v-model.trim="form.bio" class="textarea" rows="3" /></label>
      <label class="field"><span class="field-label">Résumé link</span><input v-model.trim="form.resume_link" class="input" type="url" placeholder="https://" /></label>
      <button class="btn btn-primary" type="submit" :disabled="busy">{{ busy ? 'Saving…' : 'Save profile' }}</button>
    </form>
  </div>
</template>

<style scoped>
.profile { max-width: 620px; }
.chips { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
.chips li { font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--match-soft); color: var(--match); }
</style>
