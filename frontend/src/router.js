import { createRouter, createWebHistory } from 'vue-router'
import Login from '@/views/Login.vue'
import Signup from '@/views/Signup.vue'
import RecruiterDashboard from '@/views/RecruiterDashboard.vue'
import ApplicantDashboard from '@/views/ApplicantDashboard.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'login',
      component: Login
    },
    {
      path: '/register',
      name: 'register',
      component: Signup
    },
    {
      path: '/admin',
      name: 'recruiter_dashboard',
      component: RecruiterDashboard,
      meta: { requiresAuth: true, role: 'recruiter' }
    },
    {
      path: '/dashboard',
      name: 'applicant_dashboard',
      component: ApplicantDashboard,
      meta: { requiresAuth: true, role: 'applicant' }
    }
  ]
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  let role = localStorage.getItem('role')

  if (role && role !== 'recruiter' && role !== 'applicant') {
    role = null
  }

  if (to.meta.requiresAuth) {
    if (!token || !role) {
      next({ name: 'login' })
    } else if (to.meta.role && to.meta.role !== role) {
      if (role === 'recruiter' && to.name !== 'recruiter_dashboard') {
        next({ name: 'recruiter_dashboard' })
      } else if (role === 'applicant' && to.name !== 'applicant_dashboard') {
        next({ name: 'applicant_dashboard' })
      } else {
        next()
      }
    } else {
      next()
    }
  } else {
    if (token && role && (to.name === 'login' || to.name === 'register')) {
      if (role === 'recruiter' && to.name !== 'recruiter_dashboard') {
        next({ name: 'recruiter_dashboard' })
      } else if (role === 'applicant' && to.name !== 'applicant_dashboard') {
        next({ name: 'applicant_dashboard' })
      } else {
        next()
      }
    } else {
      next()
    }
  }
})

export default router
