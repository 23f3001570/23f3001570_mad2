<template>
    <div>
        <div>
            <div @click="$router.push('/admin')">
                <h1>Admin page</h1>
            </div>
            <div v-on:click="$router.push('/student')">
                <h1>Student Page</h1>
            </div>
        </div>
    </div>
</template>

<script>
    export default {
        name: 'LandingPage',
    }
</script>