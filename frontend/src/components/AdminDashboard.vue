<template>
    <div class="admin-dashboard">
        <header>
            <h1>Welcome Admin</h1>
            <h1>Admin Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
        </header>
            <div class="pending-approvals" v-if="pendingCompanies.length > 0">
                <h2>Pending Company Approvals - {{pendingCompanies.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="company in pendingCompanies" :key="company.id">
                            <div class="card pending">
                                <h2>Official Name: {{ company.company_name }}</h2>
                                <p>Website: <a :href="company.company_website" target="_blank">Link</a></p>
                                <p>Location: {{ company.company_location }}</p>
                                <p>Description: {{ company.company_description }}</p>
                                <button @click="approveCompany(company.id)">Approve</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div class="pending-approvals" v-if="pendingDrives.length > 0">
                <h2>Pending Drive Approvals - {{pendingDrives.length}}</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="drive in pendingDrives" :key="drive.id">
                            <div class="card pending">
                                <h2>Company Name: {{ drive.company_name}}</h2>
                                <p>Location: {{ drive.drive_location }}</p>
                                <p>Description: {{ drive.job_description }}</p>
                                <p>Min CGPA: {{ drive.min_cgpa }}</p>
                                <p>Branch Eligibility: {{ drive.branch_eligibility }}</p>
                                <p>Drive Date: {{ drive.drive_date }}</p>
                                <p>Salary Package: {{ drive.salary_package }}</p>
                                <p>Deadline: {{ drive.deadline }}</p>
                                <button @click="approveDrive(drive.id)" class="approve-btn">Approve</button>
                                <button @click="rejectDrive(drive.id)">Reject</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>

            <div class="pending-approvals" v-if="approvedCompanies.length > 0">
                <div class="search-bar">
                    <h2>Approved Company Details - {{filteredCompanies.length}}</h2>
                    <input type="text" v-model="searchCompany" placeholder="Search by company name" />
                </div>
                <ul>
                    <div class="card-div">
                    <div v-if="filteredCompanies.length==0">No Companies found</div>
                    <li v-for="company in filteredCompanies" :key="company.id">
                            <div class="card" :class="{'blacklisted': !company.is_active}">
                                <h2>Official Name: {{ company.company_name }}</h2>
                                <p>Website: <a :href="company.company_website" target="_blank">Link</a></p>
                                <p>Location: {{ company.company_location }}</p>
                                <p>Description: {{ company.company_description }}</p>
                                <button @click="revokeCompanyApproval(company.id)">Revoke Approval</button>
                                <button @click="blackListCompany(company.id)">{{company.is_active?'Blacklist':'Remove from Blacklist'}}</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>

            <div class="pending-approvals" v-if="approvedDrives.length > 0">
                <div class="search-bar">
                    <h2>Approved Drives - {{filteredDrives.length}}</h2>
                    <input type="text" v-model="searchDrive" placeholder="Search by drive title" />
                </div>
                <ul>
                    <div class="card-div">
                    <div v-if="filteredDrives.length==0">No Drives found</div>
                    <li v-for="drive in filteredDrives" :key="drive.id">
                            <div class="card approved" >
                                <h2>Company Name: {{ drive.company_name}}</h2>
                                <p>Location: {{ drive.drive_location }}</p>
                                <p>Description: {{ drive.job_description }}</p>
                                <p>Min CGPA: {{ drive.min_cgpa }}</p>
                                <p>Branch Eligibility: {{ drive.branch_eligibility }}</p>
                                <p>Drive Date: {{ drive.drive_date }}</p>
                                <p>Salary Package: {{ drive.salary_package }}</p>
                                <p>Deadline: {{ drive.deadline }}</p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div class="pending-approvals" v-if="students.length > 0">
                <div class="search-bar">
                    <h2>Student Details - {{filteredStudents.length}}</h2>
                    <input type="text" v-model="searchStudent" placeholder="Search by student name" />
                </div>
                <ul>
                    <div class="card-div ">
                    <div v-if="filteredStudents.length==0">No Students found</div>
                    <li v-else v-for="student in filteredStudents" :key="student.id">
                            <div class="card" :class="{'blacklisted': !student.is_active}">
                                <h2>Official Name: {{ student.full_name }}</h2>
                                <p>Branch: {{ student.branch }}</p>
                                <p>CGPA: {{ student.cgpa }}</p>
                                <p>Graduation Year: {{ student.graduation_year }}</p>
                                <p>Contact Number: {{ student.contact_number }}</p>
                                <p>Address: {{ student.address }}</p>
                                <p>Resume: <a :href="student.skills" target="_blank">Download</a></p>
                                <button @click="blackListStudent(student.id)">{{student.is_active?'Blacklist':'Remove from Blacklist'}}</button>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div class="pending-approvals" v-if="applications.length > 0">
                <div class="search-bar">
                    <h2>Application Details - {{filteredApplications.length}}</h2>
                    <input type="text" v-model="searchApplication" placeholder="Search by student name" />
                </div>
                <ul>
                    <div class="card-div ">
                    <div v-if="filteredApplications.length==0">No Applications found</div>
                    <li v-else v-for="application in filteredApplications" :key="application.id">
                            <div class="card" :class="{'pending': application.status === 'Applied', 'approved': application.status === 'Shortlisted', 'rejected': application.status === 'Rejected'}">
                                <h2>Student Name: {{ application.student_name }}</h2>
                                <h2>Company Name: {{ application.company_name }}</h2>
                                <p>Branch: {{ application.student_branch }}</p>
                                <p>CGPA: {{ application.student_cgpa }}</p>
                                <p>Graduation Year: {{ application.student_graduation_year }}</p>
                                <p>Contact Number: {{ application.student_contact_number }}</p>
                                <p>Job Description: {{ application.job_description }}</p>
                                <p>Salary Package: {{ application.salary_package }}</p>
                                <p>Application Status: {{ application.status }}</p>
                                <p>Interview Date: {{ application.interview_date || 'Not scheduled' }}</p>
                                <p>Resume: <a :href="application.resume_link" target="_blank">Download</a></p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
        </div>
</template>


<script>
import axios from 'axios';
export default {
    name: 'AdminDashboard',
    data() {
        return {
            companies: [],
            students: [],
            pendingCompanies: [],
            approvedCompanies: [],
            drives: [],
            pendingDrives: [],
            approvedDrives: [],
            rejectedDrives: [],
            applications: [],
            searchCompany:'',
            searchStudent:'',
            searchApplication:'',
            searchDrive:''
        };
    },
    computed: {
        filteredCompanies() {
            if(!this.searchCompany) {
                return this.approvedCompanies;
            }
            return this.approvedCompanies.filter(company => 
                company.company_name.toLowerCase().includes(this.searchCompany.toLowerCase())
            );
        },
        filteredStudents() {
            if(!this.searchStudent) {
                return this.students;
            }
            return this.students.filter(student => 
                student.full_name.toLowerCase().includes(this.searchStudent.toLowerCase())
            );
        },
        filteredDrives() {
            if(!this.searchDrive) {
                return this.approvedDrives;
            }
            return this.approvedDrives.filter(drive => 
                drive.job_description.toLowerCase().includes(this.searchDrive.toLowerCase())
            );
        },
        filteredApplications() {
            if(!this.searchApplication) {
                return this.applications;
            }
            return this.applications.filter(application => 
                application.student_name.toLowerCase().includes(this.searchApplication.toLowerCase())
            );
        }
    },
    async mounted() {
        try{
            const token = localStorage.getItem('admin_token');
            const response = await axios.get('http://localhost:5000/api/get-admin-data', {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            });
            this.companies = response.data.companies;
            this.students = response.data.students;
            this.drives = response.data.drives;
            this.applications = response.data.applications;
            this.pendingCompanies = this.companies.filter(company => !company.is_approved);
            this.approvedCompanies = this.companies.filter(company => company.is_approved);
            this.pendingDrives = this.drives.filter(drive => drive.status=='Pending');
            this.approvedDrives = this.drives.filter(drive => drive.status=='Approved');
            this.rejectedDrives = this.drives.filter(drive => drive.status=='Rejected');
        } catch (error) {
            if (error.response && error.response.status === 401) {//handling expired token
                alert("Your session has expired. Please log in again.");
                localStorage.removeItem('admin_token');
                window.location.reload(); 
            }
            console.error('Error fetching admin data:', error);
        }
    },
    methods: {
        async approveCompany(companyId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.post(`http://localhost:5000/api/approve-company/${companyId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the approval
                this.pendingCompanies = this.pendingCompanies.filter(company => company.id !== companyId);
                this.approvedCompanies.push(this.companies.find(company => company.id === companyId));
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error approving company:', error);
            }
        },
        async revokeCompanyApproval(companyId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.post(`http://localhost:5000/api/revoke-company-approval/${companyId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the revocation
                this.approvedCompanies = this.approvedCompanies.filter(company => company.id !== companyId);
                this.pendingCompanies.push(this.companies.find(company => company.id === companyId));
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error revoking company approval:', error);
            }
        },
        async blackListStudent(studentId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.put(`http://localhost:5000/api/blacklist-student/${studentId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the blacklist status
                const student = this.students.find(student => student.id === studentId);
                if (student) {
                    student.is_active = !student.is_active; // Toggle the is_active status
                }
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error blacklisting student:', error);
            }
        },
        async blackListCompany(companyId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.put(`http://localhost:5000/api/blacklist-company/${companyId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the blacklist status
                const company = this.companies.find(company => company.id === companyId);
                if (company) {
                    company.is_active = !company.is_active; // Toggle the is_active status
                }
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error blacklisting company:', error);
            }
        },
        async approveDrive(driveId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.put(`http://localhost:5000/api/approve-drive/${driveId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the approval
                this.pendingDrives = this.pendingDrives.filter(drive => drive.id !== driveId);
                this.approvedDrives.push(this.drives.find(drive => drive.id === driveId));
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error approving drive:', error);
            }
        },
        async rejectDrive(driveId) {
            try {
                const token = localStorage.getItem('admin_token');
                await axios.put(`http://localhost:5000/api/reject-drive/${driveId}`, {}, {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                });
                // Updating the local state to reflect the rejection
                this.pendingDrives = this.pendingDrives.filter(drive => drive.id !== driveId);
                this.rejectedDrives.push(this.drives.find(drive => drive.id === driveId));
            } catch (error) {
                if (error.response && error.response.status === 401) {//handling expired token
                    alert("Your session has expired. Please log in again.");
                    localStorage.removeItem('admin_token');
                    window.location.reload(); 
                }
                console.error('Error rejecting drive:', error);
            }
        }
    }
};
</script>