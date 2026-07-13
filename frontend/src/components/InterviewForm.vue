<template>
    <div class="login-page">
        <h1>Schedule Interview</h1>
        <form @submit.prevent="handleSubmit">
            <div>
                <label for="datetime">Interview Date and Time:</label>
                <input type="datetime-local" id="datetime" name="datetime" v-model="form.datetime" required/>
            </div>
            <div>
                <label for="feedback">FeedBack:</label>
                <input type="text" id="feedback" name="feedback" v-model="form.feedback" required/>
            </div>
            <div class="login-actions">
                <button type="submit">Send Interview Mail</button>
                <button type="submit" @click="$emit('close-interview-form')">Cancel</button>
            </div>
        </form>
        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>
</template>

<script>
import axios from 'axios'
export default{
    name: 'InterviewForm',
    emits:['close-interview-form'],
        props: {
            studentId: {
                type: Number,
                required: true
            },
            driveId: {
                type: Number,
                required: true
            }
        },
    data(){
        return {
            errorMessage: '',
            form: {
                datetime: '',
                feedback: ''
            }
        }
    },
    methods:{
        async handleSubmit(){
            try{
                const response = await axios.put(`http://localhost:5000/api/company/schedule-interview/${this.studentId}/${this.driveId}`, this.form,{
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                    }
                });
                console.log('Interview mail sent successfully:', response.data);
                this.$emit('close-interview-form');
            }catch(error){
                if(error.response && error.response.data && error.response.data.message){
                    this.errorMessage = error.response.data.message;
                } else {
                    console.error('Interview scheduling failed:', error)
                    this.errorMessage = 'Interview scheduling failed. Please try again.'
                }
            }
        }
    }
}
</script>