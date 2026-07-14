<template>
    <div class="login-page">
        <h1>Company Registration</h1>
        <form @submit.prevent="handleRegister">
            <div>
                <label for="officialName">Official Name:</label>
                <input type="text" id="officialName" name="officialName" v-model="form.officialName" required/>
            </div>
            <div>
                <label for="companyWebsite">Company Website:</label>
                <input type="text" id="companyWebsite" name="companyWebsite" v-model="form.companyWebsite" required/>
            </div>
            <div>
                <label for="shortDescription">Short Description:</label>
                <input type="text" id="shortDescription" name="shortDescription" v-model="form.shortDescription" required/>
            </div>
            <div>
                <label for="companyLocation">Company Location:</label>
                <input type="text" id="companyLocation" name="companyLocation" v-model="form.companyLocation" required/>
            </div>
            <div>
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" v-model="form.username" required/>
            </div>
            <div>
                <label for="email">Email:</label>
                <input type="email" id="email" name="email" v-model="form.email" required/>
            </div>
            <div>
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" v-model="form.password" required/>
            </div>
            <div class="login-actions">
                <button type="submit">Register</button>
                <a href="#" @click.prevent="$emit('login-here')"><button>Already have an account? Login</button></a>
            </div>
        </form>
        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>

</template>


<script>
import axios from 'axios'

    export default{
        name: 'CompanyRegister',
        emits:['registered'],
        data(){
            return {
                errorMessage: '',
                form: {
                    officialName: '',
                    companyWebsite: '',
                    companyLocation: '',
                    username: '',
                    email: '',
                    password: '',
                    shortDescription: ''
                }
            }
        },
        methods:{
            async handleRegister(){
                try{
                    await axios.post('http://localhost:5000/api/company/register', this.form)//inside data form dictionary present so using "this"
                    this.$emit('registered')
                }catch(error){
                    if(error.response && error.response.data && error.response.data.message){
                        this.errorMessage = error.response.data.message;
                    } else {
                        console.error('Registration failed:', error)
                        this.errorMessage = 'Registration failed. Please try again.'
                    }
                }
            }
        }
    }
</script>