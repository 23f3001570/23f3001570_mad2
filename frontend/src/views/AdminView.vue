<template>
    <div v-if="!isLoggedIn">
        <AdminLogin @logged-in="handleLogin"/>
    </div>
    <div v-else>
        <AdminDashboard @logout="handleLogout"/>
    </div>
</template>
<script>
import AdminLogin from '../components/AdminLogin.vue'
import AdminDashboard from '../components/AdminDashboard.vue';

export default{
    name: 'AdminView',
    components:{
        AdminLogin,
        AdminDashboard
    },
    data(){
        return{
            isLoggedIn: false,
        }
    },
    created() {
        const token = localStorage.getItem('admin_token');
        if (token) {
            this.isLoggedIn = true;
        }
    },
    methods:{
        handleLogin(){
            this.isLoggedIn = true;
        },
        handleLogout(){
            localStorage.removeItem('admin_token');
            this.isLoggedIn = false;
        }
    }
}
</script>