<template>
    <div v-if="!isLoggedIn">
        <CompanyLogin v-if="!showRegister" @register-here="showRegister = true" @logged-in="handleLogin" />
        <CompanyRegister v-else @registered="handleRegistration" @login-here="showRegister = false" />
    </div>
    <div v-else>
        <CompanyDashboard @logout="handleLogout" v-if="!showCreateDrive && !showInterviewForm" @create-new-drive="handleCreateDrive" @schedule-interview="handleInterview"/>
        <CreateNewDrive :company="selectedCompany" v-if="showCreateDrive" @cancel="showCreateDrive = false" @submit-new-drive="showCreateDrive = false"/>
        <InterviewForm v-if="showInterviewForm" @close-interview-form="showInterviewForm = false" :studentId="studentId" :driveId="driveId"/>
    </div>
</template>
<script>
import CompanyLogin from '../components/CompanyLogin.vue'
import CompanyDashboard from '../components/CompanyDashboard.vue';
import CompanyRegister from '../components/CompanyRegister.vue';
import CreateNewDrive from '../components/CreateNewDrive.vue';
import InterviewForm from '../components/InterviewForm.vue';

export default{
    name: 'CompanyView',
    components:{
        CompanyLogin,
        CompanyDashboard,
        CompanyRegister,
        CreateNewDrive,
        InterviewForm
    },
    data(){
        return{
            isLoggedIn: false,
            showRegister: false,
            showCreateDrive: false,
            showInterviewForm: false,
            selectedCompany: {},
            studentId: null,
            driveId: null
        }
    },
    methods:{
        handleRegistration(){
            this.showRegister = false;
            // this.isLoggedIn = true;
            alert('You registration was successful!!! Please wait for admin approval before logging in.');
        },
        handleLogin(){
            this.isLoggedIn = true;
        },
        handleLogout(){
            localStorage.removeItem('company_token');
            this.isLoggedIn = false;
        },
        handleCreateDrive(company){
            this.selectedCompany = company;
            this.showCreateDrive = true;
        },
        handleInterview(studentId, driveId){
            this.studentId = studentId;
            this.driveId = driveId;
            this.showInterviewForm = true;
        }
    },
    created() {
        const token = localStorage.getItem('company_token');
        if (token) {
            this.isLoggedIn = true;
        }
    },
}
</script>