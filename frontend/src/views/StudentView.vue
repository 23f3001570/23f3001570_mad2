<template>
    <div v-if="!isLoggedIn">
        <StudentLogin v-if="!showRegister" @register-here="showRegister = true" @logged-in="handleLogin"/>
        <StudentRegister v-else @registered="handleRegistration" @login-here="showRegister = false"/>
    </div>
    <div v-else>
        <StudentDashboard />
    </div>
</template>
<script>
import StudentRegister from '../components/StudentRegister.vue'
import StudentLogin from '../components/StudentLogin.vue'
import StudentDashboard from '@/components/StudentDashboard.vue';

export default{
    name: 'StudentView',
    components:{
        StudentRegister,
        StudentLogin,
        StudentDashboard
    },
    data(){
        return{
            isLoggedIn: false,
            showRegister: true
        }
    },
    methods:{
        handleRegistration(){
            this.showRegister = false;
            this.isLoggedIn = true;
        },
        handleLogin(){
            this.isLoggedIn = true;
        }
    }
}
</script>