import { createRouter, createWebHashHistory, type RouteLocationNormalized } from 'vue-router'
import AgentHome from './views/AgentHome.vue'
import AgentSessionView from './views/AgentSessionView.vue'

const numericId = (to: RouteLocationNormalized) => ({ id: Number(to.params.id) })

export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: AgentHome },
    { path: '/sessions/:id(\\d+)', component: AgentSessionView, props: numericId },
    // Blender mode loads only when opened, because Three.js is heavy
    { path: '/blender', component: () => import('./views/ProjectList.vue'), meta: { blender: true } },
    {
      path: '/projects/:id(\\d+)',
      component: () => import('./views/ProjectView.vue'),
      props: numericId,
      meta: { blender: true },
    },
  ],
})
