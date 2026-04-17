import { createRouter, createWebHistory } from 'vue-router'
import { useGameStore } from '@/stores/gameStore'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/create',
    name: 'create',
    component: () => import('@/views/CreateRoomView.vue'),
  },
  {
    path: '/join',
    name: 'join',
    component: () => import('@/views/JoinRoomView.vue'),
  },
  {
    path: '/room/:roomId',
    name: 'lobby',
    component: () => import('@/views/LobbyView.vue'),
    beforeEnter: (to) => {
      const store = useGameStore()
      // If no identity stored, redirect to join with the room code
      if (!store.myId) {
        return { name: 'join', query: { room: to.params.roomId } }
      }
    },
  },
  {
    path: '/game/:roomId',
    name: 'game',
    component: () => import('@/views/GameView.vue'),
    beforeEnter: (to) => {
      const store = useGameStore()
      if (!store.myId) {
        return { name: 'join', query: { room: to.params.roomId } }
      }
    },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

export default router
