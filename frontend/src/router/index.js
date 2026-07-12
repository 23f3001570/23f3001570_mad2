import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from '../views/LandingPage.vue'
import AdminView from '../views/AdminView.vue'
import StudentView from '../views/StudentView.vue'
import CompanyView from '../views/CompanyView.vue'

const routes = [
  {path:'/',component: LandingPage},
  {path:'/admin',component:AdminView},
  {path:'/student',component:StudentView},
  {path:'/company',component:CompanyView}
]

const router = createRouter({
  history:createWebHistory(),
  routes
})

export default router
