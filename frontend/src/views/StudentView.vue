<template>
    <div v-if="!isLoggedIn">
        <StudentLogin v-if="!showRegister" @register-here="showRegister = true" @logged-in="handleLogin"/>
        <StudentRegister v-else @registered="handleRegistration" @login-here="showRegister = false"/>
    </div>
    <div v-else>
        <StudentDashboard v-if="!showEditProfile" @logout="handleLogout" @edit-profile="handleEditProfile" />
        <StudentEditProfile v-else @profile-updated="showEditProfile = false" @cancel-edit="showEditProfile = false" :student="selectedStudent" @logout="handleLogout"/>
    </div>
</template>
<script>
import StudentRegister from '../components/StudentRegister.vue'
import StudentLogin from '../components/StudentLogin.vue'
import StudentDashboard from '../components/StudentDashboard.vue';
import StudentEditProfile from '../components/StudentProfileEdit.vue';

export default{
    name: 'StudentView',
    components:{
        StudentRegister,
        StudentLogin,
        StudentDashboard,
        StudentEditProfile
    },
    data(){
        return{
            isLoggedIn: false,
            showRegister: false,
            showEditProfile: false,

            selectedStudent: {},
        }
    },
    created() {
        const token = localStorage.getItem('student_token');
        if (token) {
            this.isLoggedIn = true;
        }
    },
    methods:{
        handleRegistration(){
            this.showRegister = false;
            // this.isLoggedIn = true;
        },
        handleLogin(){
            this.isLoggedIn = true;
        },
        handleLogout(){
            localStorage.removeItem('student_token');
            this.isLoggedIn = false;
            this.showEditProfile = false; 

        },
        handleEditProfile(student) {
            this.selectedStudent = student;
            this.showEditProfile = true;
        }

    }
}
</script>