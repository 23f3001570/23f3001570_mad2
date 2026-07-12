<template>
    <div class="login-page">
        <h1>Company Login</h1>
        <form @submit.prevent="handleLogin">
            <div>
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" v-model="form.username" required/>
            </div>
            <div>
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" v-model="form.password" required/>
            </div>
            <div class="login-actions">
            <button type="submit">Login</button>
            <a href="#" @click.prevent="$emit('register-here')"><button>Don't have an account? Register</button></a>
            </div>
        </form>
        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>
</template>

<script>
import axios from 'axios'
export default{
    name: 'CompanyLogin',
    emits:['loggedIn'],
    data(){
        return {
            errorMessage: '',
            form: {
                username: '',
                password: ''
            }
        }
    },
    methods:{
        async handleLogin(){
            try{
                const response = await axios.post('http://localhost:5000/api/company/login', this.form)
                console.log('Login successful:', response.data)
                localStorage.setItem('company_token', response.data.data.access_token)
                this.$emit('logged-in')
            }catch(error){
                if(error.response && error.response.data && error.response.data.message){
                    this.errorMessage = error.response.data.message;
                } else {
                    console.error('Login failed:', error)
                    this.errorMessage = 'Invalid username or password'
                }
            }
        }
    }
}
</script>