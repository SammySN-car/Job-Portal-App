<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api, { errorMessage } from '@/api/client'
import { homeFor, saveSession } from '@/session'
import AuthLayout from '@/components/AuthLayout.vue'

const form = ref({ email_id: '', password: '' })
const error = ref('')
const busy = ref(false)
const route = useRoute()
const router = useRouter()

const login = async () => {
  error.value = ''
  busy.value = true
  try {
    const { data } = await api.post('/login', form.value)
    saveSession(data)
    router.push(homeFor(data.role))
  } catch (err) {
    error.value = err.response?.status === 401 ? 'That email and password do not match an account.' : errorMessage(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <AuthLayout title="Sign in" lead="Job seekers and recruiters both start here.">
    <p v-if="route.query.expired" class="notice" style="margin-top: 20px">Your session ended. Sign in again.</p>
    <p v-if="route.query.registered" class="notice notice-ok" style="margin-top: 20px">Account created. Sign in to continue.</p>
    <form class="stack-form" @submit.prevent="login">
      <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
      <label class="field"><span class="field-label">Email</span><input v-model.trim="form.email_id" class="input" type="email" autocomplete="email" required /></label>
      <label class="field"><span class="field-label">Password</span><input v-model="form.password" class="input" type="password" autocomplete="current-password" required /></label>
      <button class="btn btn-primary btn-block" type="submit" :disabled="busy">{{ busy ? 'Signing in…' : 'Sign in' }}</button>
    </form>
    <p class="muted" style="margin-top: 20px">New here? <router-link to="/register">Create an account</router-link></p>
  </AuthLayout>
</template>
