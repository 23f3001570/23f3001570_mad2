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
                <h2>Pending Company Approvals</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="company in pendingCompanies" :key="company.id">
                            <div class="card">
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
            <div class="pending-approvals" v-if="approvedCompanies.length > 0">
                <h2>Approved Company Details</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="company in approvedCompanies" :key="company.id">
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
            <div class="pending-approvals" v-if="students.length > 0">
                <h2>Student Details</h2>
                <ul>
                    <div class="card-div ">
                    <li v-for="student in students" :key="student.id">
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
            approvedCompanies: []
        };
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
            this.pendingCompanies = this.companies.filter(company => !company.is_approved);
            this.approvedCompanies = this.companies.filter(company => company.is_approved);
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
        }
    }
};
</script>