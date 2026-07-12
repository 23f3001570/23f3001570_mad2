<template>
    <header>
            <h1>Welcome {{company.company_name || 'Company'}}</h1>
            <h1>Company Dashboard</h1>
            <div class="logout-button">
                <button @click="$emit('logout')">Logout</button>
            </div>
    </header>
    <div class="login-page edit-profile-page">
        <h1>Create New Drive</h1>
        <form @submit.prevent="handleCreateDrive">
            <div>
                <label for="drive_date">Drive Date:</label>
                <input type="date" id="drive_date" name="drive_date" v-model="form.drive_date" required/>
            </div>
            <div>
                <label for="drive_location">Drive Location:</label>
                <input type="text" id="drive_location" name="drive_location" v-model="form.drive_location" required/>
            </div>
            <div>
                <label for="job_description">Job Description:</label>
                <input type="text" id="job_description" name="job_description" v-model="form.job_description" required/>
            </div>
            <div>
                <label for="salary_package">Salary Package:</label>
                <input type="number" id="salary_package" name="salary_package" v-model="form.salary_package" required/>
            </div>
            <div>
                <label for="branch_eligibility">Branch Eligibility:</label>
                <input type="text" id="branch_eligibility" name="branch_eligibility" v-model="form.branch_eligibility" required/>
            </div>
            <div>
                <label for="minimum_cgpa">Minimum CGPA:</label>
                <input type="number" step="0.01"  id="minimum_cgpa" name="minimum_cgpa" v-model="form.minimum_cgpa" required/>
            </div>
            <div>
                <label for="application_deadline">Application Deadline:</label>
                <input type="date" id="application_deadline" name="application_deadline" v-model="form.application_deadline" required/>
            </div>
            <div class="login-actions">
                <button type="submit">Create Drive</button>
                <a href="#" @click.prevent="$emit('cancel')"><button>Cancel</button></a>
            </div>
        </form>
        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </div>
</template>


<script>
import axios from 'axios'

    export default{
        name: 'CreateNewDrive',
        emits:['submit-new-drive'],
        props: {
            company: {
                type: Object,
                required: true
            }
        },
        data(){
            return {
                errorMessage: '',
                form: {
                    company_id: this.company.id,
                    drive_date: '',
                    drive_location: '',
                    job_description: '',
                    salary_package: '',
                    branch_eligibility: '',
                    minimum_cgpa: '',
                    application_deadline: ''
                }
            }
        },
        methods:{
            async handleCreateDrive(){
                try{
                    await axios.post('http://localhost:5000/api/company/create-drive', this.form,{
                        headers: {
                            'Authorization': `Bearer ${localStorage.getItem('company_token')}`
                        }
                    })//inside data form dictionary present so using "this"
                    this.$emit('submit-new-drive')
                }catch(error){
                    if(error.response && error.response.data && error.response.data.message){
                        this.errorMessage = error.response.data.message;
                    } else {
                        console.error('Failed to create drive:', error)
                        this.errorMessage = 'Failed to create drive. Please try again.'
                    }
                }
            }
        }
    }
</script>