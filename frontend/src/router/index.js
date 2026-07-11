import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from '../views/LandingPage.vue'
import AdminView from '../views/AdminView.vue'
import StudentView from '../views/StudentView.vue'

const routes = [
  {path:'/',component: LandingPage},
  {path:'/admin',component:AdminView},
  {path:'/student',component:StudentView},
]

const router = createRouter({
  history:createWebHistory(),
  routes
})

export default router
