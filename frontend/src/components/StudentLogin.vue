<template>
    <div>
        <h1>User Login</h1>
        <form @submit.prevent="handleLogin">
            <div>
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" v-model="form.username" required/>
            </div>
            <div>
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" v-model="form.password" required/>
            </div>
            <button type="submit">Login</button>
        </form>
        <a href="#" @click.prevent="$emit('register-here')">Don't have an account? Register</a>
    </div>
</template>

<script>
import axios from 'axios'
export default{
    name: 'StudentLogin',
    emits:['loggedIn'],
    data(){
        return {
            form: {
                username: '',
                password: ''
            }
        }
    },
    methods:{
        async handleLogin(){
            try{
                const response = await axios.post('http://localhost:5000/api/login', this.form)
                console.log('Login successful:', response.data)
                localStorage.setItem('token', JSON.stringify(response.data.data.access_token))
                this.$emit('logged-in')
            }catch(error){
                console.error('Login failed:', error)
            }
        }
    }
}
</script>