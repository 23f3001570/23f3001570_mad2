<template>
    <div class="admin-dashboard">
        <header>
            <h1>Welcome {{student.full_name || user.username}}</h1>
            <h1>Student Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('edit-profile',student)">Edit Profile</button>
            </div>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
        </header>
            <div class="pending-approvals" v-if="approvedCompanies.length > 0">
                <h2>Approved Company Details</h2>
                <ul>
                    <div class="card-div">
                    <li v-for="company in approvedCompanies" :key="company.id">
                            <div class="card">
                                <h2>Official Name: {{ company.company_name }}</h2>
                                <p>Website: <a :href="company.company_website" target="_blank">Link</a></p>
                                <p>Location: {{ company.company_location }}</p>
                                <p>Description: {{ company.company_description }}</p>
                            </div>
                        </li>
                    </div>
                </ul>
            </div>
            <div v-else>
                <p>No approved companies available.</p>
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
            approvedCompanies: []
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
        } catch (error) {
            if(error.response && error.response.status === 401) {
                localStorage.removeItem('student_token');
                window.location.reload();
            }
            console.error('Error fetching approved companies:', error);
        }
    },
};
</script>