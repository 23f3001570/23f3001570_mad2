<template>
    <div class="admin-dashboard">
        <header>
            <h1>Welcome {{company.company_name || user.username}}</h1>
            <h1>Company Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
        </header>
        <div class="company-details">
            <h2>Company Details</h2>
            <p><strong>Company Name:</strong> {{ company.company_name }}</p>
            <p><strong>Website:</strong> {{ company.company_website }}</p>
            <p><strong>Location:</strong> {{ company.company_location }}</p>
            <p><strong>Description:</strong> {{ company.company_description  || "No description available."}} </p>
        </div>
            <div class="pending-approvals" v-if="interviewScheduledApplications.length > 0">
                <h2>Interview Scheduled Student Lists - {{interviewScheduledApplications.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="application in interviewScheduledApplications" :key="application.id">
                            <div class="card approved">
                                <h2>Student Name: {{ application.student_name }}</h2>
                                <h2>Position Name: {{ application.job_description }}</h2>
                                <p><strong>Student CGPA:</strong> {{ application.student_cgpa }}</p>
                                <p><strong>Student Branch:</strong> {{ application.student_branch }}</p>
                                <p><strong>Resume Link:</strong> {{ application.resume_link }}</p>
                                <p><strong>Drive ID:</strong> {{ application.placement_drive_id }}</p>
                                <p><strong>Interview Date:</strong> {{ application.interview_date }}</p>
                                <p><strong>Status:</strong> {{ application.status }}</p>
                                <button class="approve-btn" @click="selectStudent(application.student_id,application.placement_drive_id)">Select</button>
                                <button @click="rejectStudent(application.student_id,application.placement_drive_id)">Reject</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div class="pending-approvals" v-if="pendingApplications.length > 0">
                <h2>Applied Student Lists - {{pendingApplications.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="application in pendingApplications" :key="application.id">
                            <div class="card">
                                <h2>Student Name: {{ application.student_name }}</h2>
                                <h2>Position Name: {{ application.job_description }}</h2>
                                <p><strong>Student CGPA:</strong> {{ application.student_cgpa }}</p>
                                <p><strong>Student Branch:</strong> {{ application.student_branch }}</p>
                                <p><strong>Resume Link:</strong> {{ application.resume_link }}</p>
                                <p><strong>Drive ID:</strong> {{ application.placement_drive_id }}</p>
                                <p><strong>Application Date:</strong> {{ application.application_date }}</p>
                                <p><strong>Status:</strong> {{ application.status }}</p>
                                <button class="approve-btn" @click="shortlistStudent(application.student_id,application.placement_drive_id)">Shortlist</button>
                                <button @click="rejectStudent(application.student_id,application.placement_drive_id)">Reject</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div v-else class="empty-data">
                <p>No applications pending.</p>
            </div>
            <div class="pending-approvals" v-if="approvedApplications.length > 0">
                <h2>Approved Student Lists - {{approvedApplications.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="application in approvedApplications" :key="application.id">
                            <div class="card approved">
                                <h2>Student Name: {{ application.student_name }}</h2>
                                <h2>Position Name: {{ application.job_description }}</h2>
                                <p><strong>Student CGPA:</strong> {{ application.student_cgpa }}</p>
                                <p><strong>Student Branch:</strong> {{ application.student_branch }}</p>
                                <p><strong>Resume Link:</strong> {{ application.resume_link }}</p>
                                <p><strong>Drive ID:</strong> {{ application.placement_drive_id }}</p>
                                <p><strong>Application Date:</strong> {{ application.application_date }}</p>
                                <p><strong>Status:</strong> {{ application.status }}</p>
                                <button class="approve-btn" @click.prevent="$emit('schedule-interview', application.student_id, application.placement_drive_id)">Schedule Interview</button>
                                <!-- <button class="approve-btn" @click="scheduleInterview(application.student_id,application.placement_drive_id)">Schedule Interview</button> -->
                                <button @click="rejectStudent(application.student_id,application.placement_drive_id)">Reject</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div class="pending-approvals" v-if="rejectedApplications.length > 0">
                <h2>Rejected Student Lists - {{rejectedApplications.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="application in rejectedApplications" :key="application.id">
                            <div class="card rejected">
                                <h2>Student Name: {{ application.student_name }}</h2>
                                <h2>Position Name: {{ application.job_description }}</h2>
                                <p><strong>Student CGPA:</strong> {{ application.student_cgpa }}</p>
                                <p><strong>Student Branch:</strong> {{ application.student_branch }}</p>
                                <p><strong>Resume Link:</strong> {{ application.resume_link }}</p>
                                <p><strong>Drive ID:</strong> {{ application.placement_drive_id }}</p>
                                <p><strong>Application Date:</strong> {{ application.application_date }}</p>
                                <p><strong>Status:</strong> {{ application.status }}</p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
        <div class="drives">
            <div class="drives-header">
                <h2>Placement Drives - {{ drives.length }}</h2>
                <a href="#" @click="$emit('create-new-drive',company)"><button>Create New Drive</button></a>
            </div>
            <div v-if="drives.length === 0" class="empty-data">
                <p>No placement drives available.</p>
            </div>
            <div class="pending-approvals" v-else>
                <ul>
                <div class="card-div">
                    <li v-for="drive in drives" :key="drive.id">
                            <div class="card" :class="{'pending': drive.status === 'Pending', 'approved': drive.status === 'Approved', 'rejected': drive.status === 'Rejected','closed': drive.is_active === false}">
                                <h3>Drive ID: {{ drive.id }}</h3>
                                <p><strong>Date:</strong> {{ drive.drive_date }}</p>
                                <p><strong>Location:</strong> {{ drive.drive_location }}</p>
                                <p><strong>Job Description:</strong> {{ drive.job_description }}</p>
                                <p><strong>Salary Package:</strong> {{ drive.salary_package }}</p>
                                <p><strong>Branch Eligibility:</strong> {{ drive.branch_eligibility }}</p>
                                <p><strong>Minimum CGPA:</strong> {{ drive.min_cgpa }}</p>
                                <p><strong>Application Deadline:</strong> {{ drive.application_deadline }}</p>
                                <p><strong>Status:</strong> {{ drive.status }}</p>
                                <button v-if="drive.status!='Closed'" @click="closeDrive(drive.id)">Close Drive</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
        </div>
    </div>
</template>


<script>
import axios from 'axios';
export default {
    name: 'CompanyDashboard',
    data() {
        return {
            company: {},
            drives: [],
            user: {},
            applications: [],
            pendingApplications:[],
            approvedApplications: [],
            rejectedApplications: [],
            interviewScheduledApplications: [],
            selectedStudents:[]
        };
    },
    async mounted() {
        try {
            const response = await axios.get('http://localhost:5000/api/company/dashboard', {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                }
            });
            this.company = response.data.company;
            this.drives = response.data.drives;
            this.user = response.data.user;
            this.applications = response.data.applications;
            this.pendingApplications = this.applications.filter(app => app.status === 'Applied' && app.drive_status!=='Closed');
            this.approvedApplications = this.applications.filter(app => app.status === 'Shortlisted' && app.drive_status==='Approved');
            this.rejectedApplications = this.applications.filter(app => app.status === 'Rejected' && app.drive_status==='Approved');
            this.interviewScheduledApplications = this.applications.filter(app => app.status === 'Interview Scheduled' && app.drive_status==='Approved');
            this.selectedStudents = this.applications.filter(app => app.status === 'Selected' && app.drive_status==='Approved');
        } catch (error) {
            if(error.response && error.response.status === 401) {
                localStorage.removeItem('company_token');
                window.location.reload();
            }
            console.error('Error fetching company details:', error);
        }
    },
    methods:{
        async shortlistStudent(studentId, driveId) {
            try{
            await axios.put(`http://localhost:5000/api/company/shortlist-student/${studentId}/${driveId}`, {}, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                }
            });
            this.pendingApplications = this.pendingApplications.filter(app => app.student_id !== studentId);
            this.approvedApplications.push(this.applications.find(app => app.student_id === studentId));
        } catch (error) {
            console.error('Error shortlisting student:', error);
        }
    },
    async rejectStudent(studentId,driveId) {
        try{
            await axios.put(`http://localhost:5000/api/company/reject-student/${studentId}/${driveId}`, {}, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                }
            });
            this.pendingApplications = this.pendingApplications.filter(app => app.student_id !== studentId);
            this.interviewScheduledApplications = this.interviewScheduledApplications.filter(app => app.student_id !== studentId);
            this.rejectedApplications.push(this.applications.find(app => app.student_id === studentId));
        } catch (error) {
            console.error('Error rejecting student:', error);
        }
    },
    async closeDrive(driveId) {
        try {
            await axios.put(`http://localhost:5000/api/company/close-drive/${driveId}`, {}, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                }
            });
            alert("Drive closed successfully!");
        } catch (error) {
            console.error('Error closing drive:', error);
        }
    },
    async selectStudent(studentId, driveId) {
        try {
            await axios.put(`http://localhost:5000/api/company/select-student/${studentId}/${driveId}`, {}, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                }
            });
            alert("Student selected successfully!");
            this.interviewScheduledApplications = this.interviewScheduledApplications.filter(app => app.student_id !== studentId);
            this.selectedStudents.push(this.applications.find(app => app.student_id === studentId));
        } catch (error) {
            console.error('Error selecting student:', error);
        }
    }
}
};
</script>