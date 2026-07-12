<template>
    <div v-if="!isLoggedIn">
        <CompanyLogin v-if="!showRegister" @register-here="showRegister = true" @logged-in="handleLogin" />
        <CompanyRegister v-else @registered="handleRegistration" @login-here="showRegister = false" />
    </div>
    <div v-else>
        <CompanyDashboard />
    </div>
</template>
<script>
import CompanyLogin from '../components/CompanyLogin.vue'
import CompanyDashboard from '../components/CompanyDashboard.vue';
import CompanyRegister from '../components/CompanyRegister.vue';

export default{
    name: 'CompanyView',
    components:{
        CompanyLogin,
        CompanyDashboard,
        CompanyRegister
    },
    data(){
        return{
            isLoggedIn: false,
            showRegister: false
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
    }
}
</script>