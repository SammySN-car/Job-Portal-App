<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { errorMessage } from '@/api/client'
import AuthLayout from '@/components/AuthLayout.vue'

const form = ref({ full_name: '', email_id: '', password: '', role: 'applicant', skills: '', resume_link: '', bio: '' })
const error = ref('')
const busy = ref(false)
const router = useRouter()

const register = async () => {
  error.value = ''
  busy.value = true
  try {
    await api.post('/register', form.value)
    router.push({ name: 'login', query: { registered: '1' } })
  } catch (err) {
    error.value = err.response?.status === 409 ? 'An account with this email already exists.' : errorMessage(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <AuthLayout title="Create an account" lead="You can change your skills later from your profile.">
    <form class="stack-form" @submit.prevent="register">
      <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
      <fieldset class="roles">
        <legend class="field-label">I'm here to</legend>
        <label class="role" :class="{ on: form.role === 'applicant' }">
          <input v-model="form.role" type="radio" value="applicant" class="sr-only" />
          <strong>Find a job</strong><span>Apply and track replies</span>
        </label>
        <label class="role" :class="{ on: form.role === 'recruiter' }">
          <input v-model="form.role" type="radio" value="recruiter" class="sr-only" />
          <strong>Hire</strong><span>Post jobs, review people</span>
        </label>
      </fieldset>
      <label class="field"><span class="field-label">Full name</span><input v-model.trim="form.full_name" class="input" autocomplete="name" required /></label>
      <label class="field"><span class="field-label">Email</span><input v-model.trim="form.email_id" class="input" type="email" autocomplete="email" required /></label>
      <label class="field"><span class="field-label">Password</span><input v-model="form.password" class="input" type="password" autocomplete="new-password" minlength="4" required /></label>
      <template v-if="form.role === 'applicant'">
        <label class="field">
          <span class="field-label">Skills</span>
          <input v-model="form.skills" class="input" placeholder="Python, SQL, Vue" />
          <span class="field-hint">Separate with commas. Jobs show which of these they ask for.</span>
        </label>
        <label class="field"><span class="field-label">Résumé link <span class="muted">(optional)</span></span><input v-model.trim="form.resume_link" class="input" type="url" placeholder="https://" /></label>
      </template>
      <button class="btn btn-primary btn-block" type="submit" :disabled="busy">{{ busy ? 'Creating…' : 'Create account' }}</button>
    </form>
    <p class="muted" style="margin-top: 20px">Already have an account? <router-link to="/">Sign in</router-link></p>
  </AuthLayout>
</template>

<style scoped>
.roles { border: 0; padding: 0; margin: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.roles legend { margin-bottom: 6px; }
.role { border: 1.5px solid var(--line-strong); border-radius: 12px; padding: 12px 14px; cursor: pointer; background: var(--surface); }
.role strong { display: block; }
.role span { font-size: 13px; color: var(--muted); }
.role.on { border-color: var(--indigo); background: var(--indigo-soft); }
.role:has(input:focus-visible) { outline: 3px solid var(--indigo); outline-offset: 2px; }
</style>
