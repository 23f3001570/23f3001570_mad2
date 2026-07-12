<template class="landing-page">
    <div>
        <div class="landing-page-header">
            <h1>Welcome to the Placement Portal Application</h1>
        </div>
        <div class="landing-page-content">
            <div class="landing-page-section">
                <div @click="$router.push('/admin')">
                    <h1>Admin Login</h1>
                </div>
            </div>
            <div class="landing-page-section">
                <div @click="$router.push('/student')">
                    <h1>Student Login</h1>
                </div>
            </div>
            <div class="landing-page-section">
                <div @click="$router.push('/company')">
                    <h1>Company Login</h1>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
    export default {
        name: 'LandingPage',
    }
</script>