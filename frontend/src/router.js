import { createRouter, createWebHistory } from 'vue-router'
import { homeFor, session } from '@/session'
import Login from '@/views/Login.vue'
import Signup from '@/views/Signup.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'login', component: Login, meta: { guest: true } },
    { path: '/register', name: 'register', component: Signup, meta: { guest: true } },
    {
      path: '/admin',
      component: () => import('@/views/RecruiterDashboard.vue'),
      meta: { role: 'recruiter' },
      children: [
        { path: '', name: 'recruiter_dashboard', component: () => import('@/components/RecruiterJobs.vue') },
        { path: 'candidates', name: 'recruiter_candidates', component: () => import('@/components/RecruiterCandidates.vue') },
        { path: 'summary', name: 'recruiter_summary', component: () => import('@/components/RecruiterSummary.vue') },
      ],
    },
    {
      path: '/dashboard',
      component: () => import('@/views/ApplicantDashboard.vue'),
      meta: { role: 'applicant' },
      children: [
        { path: '', name: 'applicant_dashboard', component: () => import('@/components/ApplicantJobs.vue') },
        { path: 'applications', name: 'applicant_applications', component: () => import('@/components/ApplicantApplications.vue') },
        { path: 'profile', name: 'applicant_profile', component: () => import('@/components/ApplicantProfile.vue') },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  const { token, role } = session()
  const signedIn = token && (role === 'recruiter' || role === 'applicant')
  if (to.meta.guest) return signedIn ? homeFor(role) : true
  const needed = to.matched.find((r) => r.meta.role)?.meta.role
  if (needed) {
    if (!signedIn) return { name: 'login' }
    if (needed !== role) return homeFor(role)
  }
  return true
})

export default router
