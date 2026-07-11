<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

const router = useRouter()
const currentTab = ref('jobs')
const token = ref('')
const message = ref('')
const isSuccess = ref(false)

// Data arrays
const jobs = ref([])
const applications = ref([])

// Form states
const showAddForm = ref(false)
const showEditForm = ref(false)
const newJob = ref({ title: '', description: '', company: '', location: '', salary_min: '', salary_max: '', skills_required: '', deadline: '' })
const editJobData = ref({ id: null, title: '', description: '', company: '', location: '', salary_min: '', salary_max: '', skills_required: '', deadline: '', status: 'open' })

// Charts
const summaryChartRef = ref(null)
const summaryChartInstance = ref(null)

onMounted(() => {
    token.value = localStorage.getItem('token')
    const role = localStorage.getItem('role')
    if (!token.value || role !== 'recruiter') {
        router.push('/')
        return
    }
    fetchMyJobs()
})

const switchTab = (tab) => {
    currentTab.value = tab
    message.value = ''
    if (tab === 'jobs') fetchMyJobs()
    if (tab === 'apps') fetchApplications()
    if (tab === 'summary') fetchSummary()
}

// 1. My Job Listings functions
const fetchMyJobs = async () => {
    try {
        const res = await axios.get('http://localhost:5000/admin/home', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        jobs.value = res.data.my_jobs
    } catch (err) {
        message.value = 'Failed to load jobs'
        isSuccess.value = false
    }
}

const addJob = async () => {
    try {
        const res = await axios.post('http://localhost:5000/admin/add_lot', newJob.value, {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        message.value = res.data.message || 'Job posted successfully!'
        isSuccess.value = true
        showAddForm.value = false
        newJob.value = { title: '', description: '', company: '', location: '', salary_min: '', salary_max: '', skills_required: '', deadline: '' }
        fetchMyJobs()
    } catch (err) {
        message.value = err.response?.data?.message || 'Failed to post job'
        isSuccess.value = false
    }
}

const editJob = (job) => {
    editJobData.value = { ...job }
    showEditForm.value = true
    showAddForm.value = false
}

const updateJob = async () => {
    try {
        const res = await axios.put(`http://localhost:5000/admin/edit_lot/${editJobData.value.id}`, editJobData.value, {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        message.value = res.data.message || 'Job listing updated'
        isSuccess.value = true
        showEditForm.value = false
        fetchMyJobs()
    } catch (err) {
        message.value = err.response?.data?.message || 'Failed to update job'
        isSuccess.value = false
    }
}

const deleteJob = async (jobId) => {
    if (!confirm('Are you sure you want to delete this job listing?')) return
    try {
        const res = await axios.delete(`http://localhost:5000/admin/delete_lot/${jobId}`, {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        message.value = res.data.message || 'Job listing deleted'
        isSuccess.value = true
        fetchMyJobs()
    } catch (err) {
        message.value = err.response?.data?.message || 'Cannot delete job with active applications'
        isSuccess.value = false
    }
}

// 2. Applications Queue functions
const fetchApplications = async () => {
    try {
        const res = await axios.get('http://localhost:5000/user/home', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        applications.value = res.data.all_applications
    } catch (err) {
        message.value = 'Failed to load applications list'
        isSuccess.value = false
    }
}

const reviewApplication = async (appId, action) => {
    try {
        const res = await axios.put(`http://localhost:5000/user/release/${appId}`, { status: action }, {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        message.value = `Candidate application marked as ${action}`
        isSuccess.value = true
        fetchApplications()
    } catch (err) {
        message.value = err.response?.data?.message || 'Failed to update status'
        isSuccess.value = false
    }
}

// 3. Analytics Summary reports
const fetchSummary = async () => {
    try {
        const res = await axios.get('http://localhost:5000/admin/summary', {
            headers: { Authorization: `Bearer ${token.value}` }
        })
        const data = res.data.apps_per_job || []
        
        if (data.length > 0) {
            if (summaryChartInstance.value) summaryChartInstance.value.destroy()
            summaryChartInstance.value = new Chart(summaryChartRef.value, {
                type: 'bar',
                data: {
                    labels: data.map(d => d.title),
                    datasets: [
                        { label: 'Shortlisted', data: data.map(d => d.shortlisted), backgroundColor: 'rgba(40, 167, 69, 0.7)' },
                        { label: 'Pending', data: data.map(d => d.pending), backgroundColor: 'rgba(255, 193, 7, 0.7)' },
                        { label: 'Rejected', data: data.map(d => d.rejected), backgroundColor: 'rgba(220, 53, 69, 0.7)' }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
                }
            })
        }
    } catch (err) {
        message.value = 'Failed to load analytics summary'
        isSuccess.value = false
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
            <h2>Recruiter Console</h2>
            <span class="badge bg-secondary">Hiring Manager</span>
        </div>
        
        <nav class="nav nav-pills flex-column flex-sm-row mb-4 p-2 bg-light rounded shadow-sm">
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'jobs' }" @click="switchTab('jobs')">My Job Listings</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'apps' }" @click="switchTab('apps')">Applicants Queue</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0" :class="{ active: currentTab === 'summary' }" @click="switchTab('summary')">Hiring reports</button>
            <button class="flex-sm-fill text-sm-center nav-link border-0 text-danger" @click="logout">Logout</button>
        </nav>

        <div v-if="message" class="alert mb-3" :class="isSuccess ? 'alert-success' : 'alert-danger'" role="alert">
            {{ message }}
        </div>

        <div class="card shadow-sm border-0">
            <div class="card-body p-4">
                
                <!-- MY JOBS LISTINGS TAB -->
                <div v-if="currentTab === 'jobs'">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h4>Manage Postings</h4>
                        <button class="btn btn-success btn-sm" @click="showAddForm = !showAddForm; showEditForm = false">
                            {{ showAddForm ? 'Cancel' : 'Post A Job' }}
                        </button>
                    </div>

                    <!-- Add Job Form -->
                    <div v-if="showAddForm" class="card bg-light mb-4 shadow-sm border-0">
                        <div class="card-body">
                            <h5>Create Job Posting</h5>
                            <form @submit.prevent="addJob">
                                <div class="row g-3">
                                    <div class="col-md-6">
                                        <label class="form-label">Job Title</label>
                                        <input type="text" class="form-control" v-model="newJob.title" required placeholder="e.g. Senior Software Engineer">
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label">Company Name</label>
                                        <input type="text" class="form-control" v-model="newJob.company" required>
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Location</label>
                                        <input type="text" class="form-control" v-model="newJob.location" required placeholder="e.g. Bangalore, Remote">
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Min Salary ($)</label>
                                        <input type="number" class="form-control" v-model.number="newJob.salary_min">
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Max Salary ($)</label>
                                        <input type="number" class="form-control" v-model.number="newJob.salary_max">
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label">Skills Required (Comma separated)</label>
                                        <input type="text" class="form-control" v-model="newJob.skills_required" placeholder="e.g. Python, Django, AWS">
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label">Application Deadline</label>
                                        <input type="date" class="form-control" v-model="newJob.deadline" required>
                                    </div>
                                    <div class="col-md-12">
                                        <label class="form-label">Job Description</label>
                                        <textarea class="form-control" v-model="newJob.description" rows="3" required></textarea>
                                    </div>
                                </div>
                                <button type="submit" class="btn btn-primary mt-3 btn-sm">Publish Posting</button>
                            </form>
                        </div>
                    </div>

                    <!-- Edit Job Form -->
                    <div v-if="showEditForm" class="card bg-light mb-4 shadow-sm border-0 border-start border-primary border-4">
                        <div class="card-body">
                            <h5>Edit Posting: {{ editJobData.title }}</h5>
                            <form @submit.prevent="updateJob">
                                <div class="row g-3">
                                    <div class="col-md-6">
                                        <label class="form-label">Job Title</label>
                                        <input type="text" class="form-control" v-model="editJobData.title" required>
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label">Company Name</label>
                                        <input type="text" class="form-control" v-model="editJobData.company" required>
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Location</label>
                                        <input type="text" class="form-control" v-model="editJobData.location" required>
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Min Salary ($)</label>
                                        <input type="number" class="form-control" v-model.number="editJobData.salary_min">
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Max Salary ($)</label>
                                        <input type="number" class="form-control" v-model.number="editJobData.salary_max">
                                    </div>
                                    <div class="col-md-6">
                                        <label class="form-label">Skills Required</label>
                                        <input type="text" class="form-control" v-model="editJobData.skills_required">
                                    </div>
                                    <div class="col-md-4">
                                        <label class="form-label">Application Deadline</label>
                                        <input type="date" class="form-control" v-model="editJobData.deadline" required>
                                    </div>
                                    <div class="col-md-2">
                                        <label class="form-label">Status</label>
                                        <select class="form-select" v-model="editJobData.status">
                                            <option value="open">Open</option>
                                            <option value="closed">Closed</option>
                                        </select>
                                    </div>
                                    <div class="col-md-12">
                                        <label class="form-label">Job Description</label>
                                        <textarea class="form-control" v-model="editJobData.description" rows="3" required></textarea>
                                    </div>
                                </div>
                                <div class="mt-3">
                                    <button type="submit" class="btn btn-primary me-2 btn-sm">Save Changes</button>
                                    <button type="button" class="btn btn-secondary btn-sm" @click="showEditForm = false">Cancel</button>
                                </div>
                            </form>
                        </div>
                    </div>

                    <!-- Job Listings List -->
                    <div class="row row-cols-1 row-cols-md-2 g-3">
                        <div class="col" v-for="job in jobs" :key="job.id">
                            <div class="card h-100 shadow-sm border border-light">
                                <div class="card-body">
                                    <div class="d-flex justify-content-between align-items-start">
                                        <h5 class="card-title fw-bold text-primary mb-1">{{ job.title }}</h5>
                                        <span class="badge" :class="job.status === 'open' ? 'bg-success' : 'bg-secondary'">{{ job.status }}</span>
                                    </div>
                                    <h6 class="card-subtitle mb-2 text-muted">{{ job.company }} | {{ job.location }}</h6>
                                    <p class="card-text text-muted small text-truncate mb-2">{{ job.description }}</p>
                                    
                                    <div class="bg-light p-2 rounded small mb-3">
                                        <strong>Salary:</strong> ${{ job.salary_min }} - ${{ job.salary_max }}<br>
                                        <strong>Deadline:</strong> <code class="text-danger">{{ job.deadline }}</code><br>
                                        <strong>Applicants:</strong> {{ job.total_applications }} ({{ job.shortlisted_count }} shortlisted)
                                    </div>

                                    <div class="btn-group w-100">
                                        <button class="btn btn-sm btn-outline-primary" @click="editJob(job)">Edit Details</button>
                                        <button class="btn btn-sm btn-outline-danger" @click="deleteJob(job.id)">Delete Posting</button>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div v-if="jobs.length === 0" class="col-12 text-center text-muted py-4">No job listings published yet.</div>
                    </div>
                </div>

                <!-- APPLICANTS QUEUE TAB -->
                <div v-if="currentTab === 'apps'">
                    <h4 class="mb-3">Job Applications Queue</h4>
                    <div class="table-responsive">
                        <table class="table table-striped align-middle">
                            <thead>
                                <tr>
                                    <th>App ID</th>
                                    <th>Job Title</th>
                                    <th>Applicant</th>
                                    <th>Skills</th>
                                    <th>Bio / Resume</th>
                                    <th>Cover Letter</th>
                                    <th>Applied At</th>
                                    <th>Status</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr v-for="a in applications" :key="a.id">
                                    <td>#{{ a.id }}</td>
                                    <td><strong>{{ a.job_title }}</strong></td>
                                    <td>
                                        <strong>{{ a.applicant_name }}</strong><br>
                                        <small class="text-muted">{{ a.applicant_email }}</small>
                                    </td>
                                    <td>
                                        <span class="badge bg-secondary me-1" v-for="s in a.applicant_skills.split(',')" :key="s">{{ s.trim() }}</span>
                                    </td>
                                    <td>
                                        <p class="small text-muted mb-1 text-truncate" style="max-width: 140px;">{{ a.applicant_bio }}</p>
                                        <a v-if="a.applicant_resume" :href="a.applicant_resume" target="_blank" class="btn btn-sm btn-outline-info py-0 px-2">CV 🔗</a>
                                    </td>
                                    <td><small class="text-muted text-truncate" style="max-width: 120px;">{{ a.cover_letter }}</small></td>
                                    <td><small>{{ a.applied_at }}</small></td>
                                    <td>
                                        <span class="badge text-uppercase" :class="{
                                            'bg-warning text-dark': a.status === 'pending',
                                            'bg-success': a.status === 'shortlisted',
                                            'bg-danger': a.status === 'rejected'
                                        }">{{ a.status }}</span>
                                    </td>
                                    <td>
                                        <div v-if="a.status === 'pending'" class="btn-group">
                                            <button class="btn btn-sm btn-success py-1" @click="reviewApplication(a.id, 'shortlisted')">Shortlist</button>
                                            <button class="btn btn-sm btn-danger py-1" @click="reviewApplication(a.id, 'rejected')">Reject</button>
                                        </div>
                                        <span v-else class="text-muted">-</span>
                                    </td>
                                </tr>
                                <tr v-if="applications.length === 0">
                                    <td colspan="9" class="text-center text-muted py-3">No candidates have applied for your listings yet.</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- HIRING REPORTS TAB -->
                <div v-if="currentTab === 'summary'">
                    <h4 class="mb-3">Hiring Funnel Analytics</h4>
                    <div class="card shadow-sm border-0">
                        <div class="card-body">
                            <h6 class="card-title text-center">Applications Funnel per Job Listing</h6>
                            <div style="height: 320px;">
                                <canvas ref="summaryChartRef"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

            </div>
        </div>
    </div>
</template>

<style scoped>
.nav-link {
    cursor: pointer;
    font-weight: 500;
}
.nav-link.active {
    background-color: #0d6efd !important;
    color: white !important;
}
</style>
