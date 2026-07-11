<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

const router = useRouter()
const currentTab = ref('search')
const token = ref('')
const message = ref('')
const isSuccess = ref(false)

// Data arrays
const jobs = ref([])
const myApplications = ref([])

// Form states
const selectedJob = ref(null)
const coverLetter = ref('')
const searchQuery = ref('')

// Summary stats
const totalApps = ref(0)
const pendingApps = ref(0)
const shortlistedApps = ref(0)
const rejectedApps = ref(0)

const exportMessage = ref('')
const downl = ref('')
const downR = ref(false)
let starpoll = null
let statusPoll = null

onMounted(() => {
    token.value = localStorage.getItem('token')
    const role = localStorage.getItem('role')
    if (!token.value || role !== 'applicant') {
        router.push('/')
        return
    }
    fetchJobs()
    
    // Poll application status every 5 seconds
    fetchMyApplications()
    statusPoll = setInterval(fetchMyApplications, 5000)

    const file_name = localStorage.getItem('file_name')
    if (file_name && file_name !== 'none') {
        stpoll()
    }
})

onBeforeUnmount(() => {
    if (statusPoll) clearInterval(statusPoll)
    if (starpoll) clearInterval(starpoll)
})

const switchTab = (tab) => {
    currentTab.value = tab
    message.value = ''
    if (tab === 'search') fetchJobs()
    if (tab === 'my_apps') fetchMyApplications()
    if (tab === 'summary') {
        fetchMyApplications()
        fetchSummary()
    }
}

// 1. Search & Apply functions
const fetchJobs = async () => {
    try {
        const res = await axios.get('http://localhost:5000/books', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        jobs.value = res.data.all_jobs || []
    } catch (err) {
        message.value = 'Failed to load jobs feed'
        isSuccess.value = false
    }
}

const selectJob = (job) => {
    selectedJob.value = job
    coverLetter.value = ''
    message.value = ''
}

const applyToJob = async () => {
    if (!selectedJob.value) return
    try {
        const res = await axios.post(`http://localhost:5000/user/book/${selectedJob.value.id}`, {
            job_id: selectedJob.value.id,
            cover_letter: coverLetter.value
        }, {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        message.value = res.data.message || 'Application submitted successfully!'
        isSuccess.value = true
        selectedJob.value = null
        fetchMyApplications()
        switchTab('my_apps')
    } catch (err) {
        message.value = err.response?.data?.message || 'Failed to submit application'
        isSuccess.value = false
    }
}

// 2. Track applications functions
const fetchMyApplications = async () => {
    try {
        const res = await axios.get('http://localhost:5000/user/home', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        myApplications.value = res.data.my_applications || []
    } catch (err) {
        // fail silently in background polling
    }
}

// 3. Analytics summaries & CSV functions
const fetchSummary = async () => {
    try {
        const res = await axios.get('http://localhost:5000/user/summary', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        const data = res.data
        totalApps.value = data.total
        pendingApps.value = data.pending
        shortlistedApps.value = data.shortlisted
        rejectedApps.value = data.rejected
    } catch (err) {
        // fail silently
    }
}

// CSV Export Methods
const triggerExport = async () => {
    try {
        const pat = await axios.get('http://localhost:5000/user/export_csv', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        const file_name = pat.data.file_name
        localStorage.setItem('file_name', file_name)
        exportMessage.value = 'CSV Export has been scheduled and is processing...'
        stpoll()
    } catch (err) {
        exportMessage.value = 'Failed to schedule CSV export'
    }
}

const checkdownl = async () => {
    const file_name = localStorage.getItem('file_name')
    if (!file_name || file_name === 'none') return

    try {
        const pat = await axios.get(`http://localhost:5000/user/export_csv/${file_name}`, {
            headers: { Authorization: `Bearer ${token.value}` },
            responseType: 'blob'
        })
        if (pat.status === 200) {
            downl.value = URL.createObjectURL(pat.data)
            downR.value = true
            exportMessage.value = 'CSV Export complete! Ready for download.'
            if (starpoll) {
                clearInterval(starpoll)
                starpoll = null
            }
        }
    } catch (e) {
        // Not ready yet
    }
}

const stpoll = () => {
    if (starpoll) clearInterval(starpoll)
    starpoll = setInterval(checkdownl, 3000)
}

const cleardownl = () => {
    localStorage.removeItem('file_name')
    downR.value = false
    exportMessage.value = ''
    if (downl.value) {
        URL.revokeObjectURL(downl.value)
        downl.value = ''
    }
}

const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('id')
    router.push('/')
}
</script>

<template>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2>Applicant Portal</h2>
            <span class="badge bg-primary">Candidate Space</span>
        </div>
        
        <nav class="nav nav-pills flex-column flex-sm-row mb-4 p-2 bg-light rounded shadow-sm">
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'search' }" @click="switchTab('search')">Browse Jobs</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'my_apps' }" @click="switchTab('my_apps')">My Applications</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'summary' }" @click="switchTab('summary')">Application Summary</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0 text-danger" @click="logout">Logout</button>
        </nav>

        <div v-if="message" class="alert mb-3" :class="isSuccess ? 'alert-success' : 'alert-danger'" role="alert">
            {{ message }}
        </div>

        <div class="card shadow-sm border-0">
            <div class="card-body p-4">

                <!-- BROWSE JOBS TAB -->
                <div v-if="currentTab === 'search'">
                    <div class="row">
                        <!-- Job Feed -->
                        <div class="col-md-7">
                            <h4 class="mb-3 font-semibold">Opportunities Feed</h4>
                            <input type="text" class="form-control mb-3" v-model="searchQuery" placeholder="Search by job title, location, or skills...">

                            <div class="list-group">
                                <button v-for="job in jobs.filter(j => j.status === 'open' && (j.title.toLowerCase().includes(searchQuery.toLowerCase()) || j.location.toLowerCase().includes(searchQuery.toLowerCase()) || j.skills_required.toLowerCase().includes(searchQuery.toLowerCase())))"
                                        :key="job.id"
                                        class="list-group-item list-group-item-action mb-2 border-0 shadow-sm rounded p-3"
                                        :class="{ active: selectedJob && selectedJob.id === job.id }"
                                        @click="selectJob(job)">
                                    <div class="d-flex w-100 justify-content-between align-items-center mb-1">
                                        <h5 class="mb-0 fw-bold" :class="selectedJob && selectedJob.id === job.id ? 'text-white' : 'text-primary'">{{ job.title }}</h5>
                                        <span class="badge" :class="selectedJob && selectedJob.id === job.id ? 'bg-light text-primary' : 'bg-primary'">
                                            ${{ job.salary_min }} - ${{ job.salary_max }}
                                        </span>
                                    </div>
                                    <h6 class="mb-2" :class="selectedJob && selectedJob.id === job.id ? 'text-white-50' : 'text-muted'">{{ job.company }} — {{ job.location }}</h6>
                                    
                                    <div class="d-flex flex-wrap gap-1 mt-2">
                                        <span class="badge bg-secondary-subtle text-secondary border border-secondary" v-for="skill in job.skills_required.split(',')" :key="skill">
                                            {{ skill.trim() }}
                                        </span>
                                    </div>
                                    <small class="d-block mt-2 text-danger">Apply before: {{ job.deadline }}</small>
                                </button>
                                <div v-if="jobs.length === 0" class="text-center text-muted py-4">No jobs open at this moment.</div>
                            </div>
                        </div>

                        <!-- Application Drawer -->
                        <div class="col-md-5 mt-4 mt-md-0">
                            <h4 class="mb-3">Submit Application</h4>
                            <div v-if="selectedJob" class="card shadow-sm border-0 bg-light">
                                <div class="card-body">
                                    <h5 class="card-title text-primary">{{ selectedJob.title }}</h5>
                                    <h6 class="card-subtitle mb-3 text-muted">{{ selectedJob.company }}</h6>
                                    
                                    <p class="small text-muted">{{ selectedJob.description }}</p>
                                    
                                    <div class="mb-3">
                                        <label class="form-label font-bold">Cover Letter</label>
                                        <textarea class="form-control" v-model="coverLetter" rows="4" placeholder="Briefly state why you're a great fit..." required></textarea>
                                    </div>

                                    <button class="btn btn-primary w-100 py-2" @click="applyToJob">
                                        Confirm & Submit Application
                                    </button>
                                </div>
                            </div>
                            <div v-else class="card shadow-sm border-0 text-center py-5 text-muted">
                                Select a job listing from the opportunities feed to view details and submit your application.
                            </div>
                        </div>
                    </div>
                </div>

                <!-- MY APPLICATIONS TAB -->
                <div v-if="currentTab === 'my_apps'">
                    <h4 class="mb-3">Your Sent Applications</h4>
                    <div class="table-responsive">
                        <table class="table table-striped align-middle">
                            <thead>
                                <tr>
                                    <th>App ID</th>
                                    <th>Job Title</th>
                                    <th>Company</th>
                                    <th>Location</th>
                                    <th>Deadline</th>
                                    <th>Cover Letter</th>
                                    <th>Applied At</th>
                                    <th>Status (Tracking)</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr v-for="a in myApplications" :key="a.id">
                                    <td>#{{ a.id }}</td>
                                    <td><strong>{{ a.job_title }}</strong></td>
                                    <td>{{ a.company }}</td>
                                    <td>{{ a.location }}</td>
                                    <td><code>{{ a.deadline }}</code></td>
                                    <td><small class="text-muted text-truncate" style="max-width: 160px;">{{ a.cover_letter }}</small></td>
                                    <td><small>{{ a.applied_at }}</small></td>
                                    <td>
                                        <div class="d-flex flex-column">
                                            <span class="badge text-uppercase mb-1" :class="{
                                                'bg-warning text-dark': a.status === 'pending',
                                                'bg-success': a.status === 'shortlisted',
                                                'bg-danger': a.status === 'rejected'
                                            }">{{ a.status }}</span>
                                            
                                            <!-- progress indicator -->
                                            <div class="progress" style="height: 5px; width: 100px;">
                                                <div class="progress-bar" role="progressbar" :style="{
                                                    width: a.status === 'pending' ? '50%' : '100%',
                                                    backgroundColor: a.status === 'pending' ? '#ffc107' :
                                                                    a.status === 'shortlisted' ? '#198754' : '#dc3545'
                                                }"></div>
                                            </div>
                                        </div>
                                    </td>
                                </tr>
                                <tr v-if="myApplications.length === 0">
                                    <td colspan="8" class="text-center text-muted py-3">No applications submitted yet. Browse jobs to apply!</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- ANALYTICS & EXPORT TAB -->
                <div v-if="currentTab === 'summary'">
                    <h4 class="mb-3">Application History Summary</h4>
                    
                    <div class="row mb-4">
                        <div class="col-md-3">
                            <div class="card bg-primary text-white shadow-sm border-0">
                                <div class="card-body text-center">
                                    <h6>Total Submitted</h6>
                                    <h3>{{ totalApps }}</h3>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card bg-warning text-dark shadow-sm border-0">
                                <div class="card-body text-center">
                                    <h6>Pending Review</h6>
                                    <h3>{{ pendingApps }}</h3>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card bg-success text-white shadow-sm border-0">
                                <div class="card-body text-center">
                                    <h6>Shortlisted 🎉</h6>
                                    <h3>{{ shortlistedApps }}</h3>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card bg-danger text-white shadow-sm border-0">
                                <div class="card-body text-center">
                                    <h6>Rejected</h6>
                                    <h3>{{ rejectedApps }}</h3>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- CSV Export Section -->
                    <hr class="my-4">
                    <div class="d-flex align-items-center flex-wrap gap-3">
                        <button class="btn btn-outline-primary" @click="triggerExport">Export Application History (CSV)</button>
                        <button v-if="downR" class="btn btn-secondary text-sm" @click="cleardownl">Clear Export</button>
                    </div>

                    <div v-if="exportMessage" class="alert mt-3" :class="downR ? 'alert-success' : 'alert-info'" role="alert">
                        {{ exportMessage }}
                        <div v-if="downR" class="mt-2">
                            <a :href="downl" target="_blank" class="btn btn-success btn-sm" download="application_history.csv">Download CSV</a>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    </div>
</template>

<style scoped>
.list-group-item {
    cursor: pointer;
    transition: all 0.2s ease;
    border: 1px solid rgba(0,0,0,.125) !important;
}
.list-group-item.active {
    background-color: #0d6efd !important;
    border-color: #0d6efd !important;
}
.nav-link {
    cursor: pointer;
    font-weight: 500;
}
.nav-link.active {
    background-color: #0d6efd !important;
    color: white !important;
}
</style>
