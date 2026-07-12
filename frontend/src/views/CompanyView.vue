<template>
    <div v-if="!isLoggedIn">
        <CompanyLogin v-if="!showRegister" @register-here="showRegister = true" @logged-in="handleLogin" />
        <CompanyRegister v-else @registered="handleRegistration" @login-here="showRegister = false" />
    </div>
    <div v-else>
        <CompanyDashboard @logout="handleLogout" v-if="!showCreateDrive" @create-new-drive="handleCreateDrive"/>
        <CreateNewDrive :company="selectedCompany" v-else  @cancel="showCreateDrive = false" @submit-new-drive="showCreateDrive = false"/>
    </div>
</template>
<script>
import CompanyLogin from '../components/CompanyLogin.vue'
import CompanyDashboard from '../components/CompanyDashboard.vue';
import CompanyRegister from '../components/CompanyRegister.vue';
import CreateNewDrive from '../components/CreateNewDrive.vue';

export default{
    name: 'CompanyView',
    components:{
        CompanyLogin,
        CompanyDashboard,
        CompanyRegister,
        CreateNewDrive
    },
    data(){
        return{
            isLoggedIn: false,
            showRegister: false,
            showCreateDrive: false,

            selectedCompany: {},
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