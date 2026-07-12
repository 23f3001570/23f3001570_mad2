<template>
        <header>
            <h1>Welcome {{student.full_name || user.username}}</h1>
            <h1>Student Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
        </header>
    <div class="login-page edit-profile-page">
        <h1>Edit Profile</h1>
        <form @submit.prevent="handleUpdateProfile">
            <div>
                <label for="full_name">Full Name:</label>
                <input type="text" id="full_name" name="full_name" v-model="form.full_name" required/>
            </div>
            <div>
                <label for="date_of_birth">Date of Birth:</label>
                <input type="date" id="date_of_birth" name="date_of_birth" v-model="form.date_of_birth" required/>
            </div>
            <div>
                <label for="branch">Branch:</label>
                <input type="text" id="branch" name="branch" v-model="form.branch" required/>
            </div>
            <div>
                <label for="contact_number">Contact Number:</label>
                <input type="text" id="contact_number" name="contact_number" v-model="form.contact_number" required/>
            </div>
            <div>
                <label for="address">Address:</label>
                <input type="text" id="address" name="address" v-model="form.address" required/>
            </div>
            <div>
                <label for="cgpa">CGPA:</label>
                <input type="number" step="0.01" id="cgpa" name="cgpa" v-model="form.cgpa" required/>
            </div>
            <div>
                <label for="skills">Skills:</label>
                <input type="text" id="skills" name="skills" v-model="form.skills" required/>
            </div>
            <div>
                <label for="graduation_year">Graduation Year:</label>
                <input type="number" id="graduation_year" name="graduation_year" v-model="form.graduation_year" required/>
            </div>
            <!-- <div class="login-actions-admin">
                <button type="submit">Update Profile</button>
            </div> -->
            <div class="login-actions">
                <button type="submit">Update Profile</button>
                <a href="#" @click.prevent="$emit('cancel-edit')"><button>Cancel</button></a>
            </div>
        </form>
        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>
</template>

<script>
import axios from 'axios'
export default{
    name: 'StudentEditProfile',
    emits:['profile-updated'],
    props: {
        student: {
            type: Object,
            required: true
        }
    },
    data(){
        return {
            errorMessage: '',
            form: {
                full_name: '',
                date_of_birth: '',
                branch: '',
                cgpa: '',
                skills: '',
                graduation_year: '',
                contact_number: '',
                address: ''

            }
        }
    },
    mounted() {
        // Initialize form data with the student prop
        this.form.full_name = this.student.full_name || '';
        this.form.date_of_birth = this.student.date_of_birth || '';
        this.form.branch = this.student.branch || '';
        this.form.cgpa = this.student.cgpa || '';
        this.form.skills = this.student.skills || '';
        this.form.graduation_year = this.student.graduation_year || '';
        this.form.contact_number = this.student.contact_number || '';
        this.form.address = this.student.address || '';
    },
    methods:{
        async handleUpdateProfile(){
            try{
                const response = await axios.put('http://localhost:5000/api/student/edit-profile', this.form, {
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('student_token')}`
                    }
                })
                console.log('Profile updated successfully:', response.data)
                this.$emit('profile-updated')
            }catch(error){
                if(error.response && error.response.data && error.response.data.message){
                    this.errorMessage = error.response.data.message;
                } else {
                    console.error('Profile update failed:', error)
                    this.errorMessage = 'Failed to update profile'
                }
            }
        }
    }
}
</script>