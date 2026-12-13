import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Interview from '../views/Interview.vue'
import Report from '../views/Report.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'Home', component: Home },
    { path: '/interview', name: 'Interview', component: Interview },
    { path: '/report', name: 'Report', component: Report }
  ]
})

export default router