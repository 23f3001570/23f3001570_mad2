<template>
    <div class="admin-dashboard">
        <header>
            <h1>Welcome {{student.full_name || user.username}}</h1>
            <h1>Student Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('edit-profile',student)">Edit Profile</button>
            </div>
            <div class="logout-button">
                <button @click="exportData">Export Data</button>
            </div>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
        </header>
            <div class="pending-approvals" v-if="upcomingDrives.length > 0">
                <h2>Upcoming Placement Drives - {{ upcomingDrives.length }}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="drive in upcomingDrives" :key="drive.id">
                        <div class="card">
                                <h2>Company Name: {{ drive.company_name }}</h2>
                                <h3>Job Description: {{ drive.job_description }}</h3><br>
                                <p>Location: <strong>{{ drive.drive_location }}</strong></p>
                                <p>Drive Date: <strong>{{ drive.drive_date }}</strong></p>
                                <p>Salary Package: <strong>{{ drive.salary_package }}</strong></p>
                                <p>Branch Eligibility: <strong>{{ drive.branch_eligibility }}</strong></p>
                                <p>Minimum CGPA: <strong>{{ drive.min_cgpa }}</strong></p>
                                <p>Deadline: <strong>{{ drive.drive_deadline }}</strong></p>
                                <p>Eligible: <strong>{{ drive.is_eligible ? 'Yes' : 'No' }}</strong></p>
                                <p>Has Applied: <strong>{{ drive.has_applied ? 'Yes' : 'No' }}</strong></p>
                                <button v-if="drive.is_eligible" @click.prevent="applyForDrive(drive.id)">Apply</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div v-else class="empty-data">
                <h2>No Upcoming drives.</h2>
            </div>
            <div class="pending-approvals" >
                <h2>Applied Placement Drives - {{ appliedDrives.length }}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="drive in appliedDrives" :key="drive.id">
                        <div class="card" :class="{ 'pending': drive.application_status === 'Applied', 'approved': drive.application_status === 'Shortlisted', 'rejected': drive.application_status === 'Rejected' }">
                                <h2>Company Name: {{ drive.company_name }}</h2>
                                <h3>Job Description: {{ drive.job_description }}</h3><br>
                                <p>Location: <strong>{{ drive.drive_location }}</strong></p>
                                <p>Drive Date: <strong>{{ drive.drive_date }}</strong></p>
                                <p>Salary Package: <strong>{{ drive.salary_package }}</strong></p>
                                <p>Branch Eligibility: <strong>{{ drive.branch_eligibility }}</strong></p>
                                <p>Minimum CGPA: <strong>{{ drive.min_cgpa }}</strong></p>
                                <p>Deadline: <strong>{{ drive.drive_deadline }}</strong></p>
                                <p>Eligible: <strong>{{ drive.is_eligible ? 'Yes' : 'No' }}</strong></p>
                                <p>Has Applied: <strong>{{ drive.has_applied ? 'Yes' : 'No' }}</strong></p>
                                <p>Application Status: <strong>{{ drive.application_status }}</strong></p>
                                <p v-if="drive.application_status === 'Shortlisted'">Interview Date: <strong>{{ drive.interview_date || 'updated soon' }}</strong></p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <!-- <div v-else class="empty-data">
                <h2>No Applied drives.</h2>
            </div> -->
            <div class="pending-approvals" v-if="approvedCompanies.length > 0">
                <h2>Approved Company Details - {{ approvedCompanies.length }}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="company in approvedCompanies" :key="company.id">
                            <div class="card">
                                <h2>Official Name: {{ company.company_name }}</h2>
                                <p>Website: <a :href="company.company_website" target="_blank">Link</a></p>
                                <p>Location: <strong>{{ company.company_location }}</strong></p>
                                <p>Description: <strong>{{ company.company_description }}</strong></p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div v-else class="empty-data">
                <h2>No approved companies available.</h2>
            </div>
        </div>
</template>


<script>
import axios from 'axios';
export default {
    name: 'AdminDashboard',
    data() {
        return {
            student: {},
            user: {},
            approvedCompanies: [],
            allDrives: [],
            appliedDrives: [],
            upcomingDrives: [],
        };
    },
    async mounted() {
        try {
            const response = await axios.get('http://localhost:5000/api/student/dashboard', {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('student_token')}`
                }
            });
            this.user=response.data.user;
            this.student = response.data.student;
            this.approvedCompanies = response.data.companies;
            this.allDrives = response.data.drives;
            this.appliedDrives = this.allDrives.filter(drive => drive.has_applied || drive.application_status==='Applied'||drive.application_status==='Shortlisted'||drive.application_status==='Rejected'||drive.application_status==='Interview Scheduled'||drive.application_status==='Selected');
            this.upcomingDrives = this.allDrives.filter(drive => !drive.has_applied && new Date(drive.drive_deadline) >= new Date());
        } catch (error) {
            if(error.response && error.response.status === 401) {
                localStorage.removeItem('student_token');
                window.location.reload();
            }
            console.error('Error fetching approved companies:', error);
        }
    },
    methods:{
        async applyForDrive(driveId) {
            try {
                const response = await axios.post(`http://localhost:5000/api/student/apply/${driveId}`, {}, {
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('student_token')}`
                    }
                });
                alert(response.data.message);
                this.upcomingDrives=this.upcomingDrives.filter(drive=>drive.id!=driveId)
                this.appliedDrives.push(this.allDrives.find(drive=>drive.id==driveId))
            } catch (error) {
                if(error.response && error.response.status === 401) {
                    localStorage.removeItem('student_token');
                    window.location.reload();
                } else if (error.response && error.response.data && error.response.data.error) {
                    alert(error.response.data.error);
                } else {
                    console.error('Error applying for drive:', error);
                }
            }
        },
        async exportData() {
            try {
                const response = await axios.post('http://localhost:5000/api/student/export', {}, {
                    headers: {
                        authorization: `Bearer ${localStorage.getItem('student_token')}` 
                    }
                });
                alert(response.data.message);
            } catch (error) {
                if(error.response && error.response.status === 401) {
                    localStorage.removeItem('student_token');
                    window.location.reload();
                } else if (error.response && error.response.data && error.response.data.error) {
                    alert(error.response.data.error);
                } else {
                    console.error('Error exporting data:', error);
                }
            }
        }
    }
};
</script>