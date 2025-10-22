import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import LoginPage from '@/views/LoginPage.vue'
import ReadabilityTesterPage from '@/views/ReadabilityTesterPage.vue'
import UserManagementPage from '@/views/UserManagementPage.vue'
import UserProfilePage from '@/views/UserProfilePage.vue'
import QuestionGeneratorPage from '@/views/QuestionGeneratorPage.vue'
import StoryExplorationPage from '@/views/StoryExplorationPage.vue'
import AppSettingsPage from '@/views/AppSettingsPage.vue'
import GroupEditorPage from '@/views/GroupEditorPage.vue'
import AssessmentReviewPage from '@/views/AssessmentReviewPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: ReadabilityTesterPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/login',
      name: 'login',
      component: LoginPage
    },
    {
      path: '/users',
      name: 'users',
      component: UserManagementPage,
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/profile',
      name: 'profile',
      component: UserProfilePage,
      meta: { requiresAuth: true }
    },
    {
      path: '/stories/:id/questions',
      name: 'submission-questions',
      component: QuestionGeneratorPage,
      meta: { requiresAuth: true }
    },
    // Catch-all route to redirect unknown paths to the home page
    {
      path: '/groups/new',
      name: 'group-new',
      component: GroupEditorPage,
      meta: { requiresAuth: true } // Add role check if needed
    },
    {
      path: '/groups/:id/edit',
      name: 'group-edit',
      component: GroupEditorPage,
      meta: { requiresAuth: true } // Add role check if needed
    },
    {
      path: '/app-settings',
      name: 'app-settings',
      component: AppSettingsPage,
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/explore/:id/assessment/:assessmentId',
      name: 'story-exploration',
      component: StoryExplorationPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/assessments-review/:reviewId',
      name: 'assessment-review',
      component: AssessmentReviewPage,
      meta: { requiresAuth: true } // Potentially requiresAdmin or specific role
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/'
    }
  ]
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  const isAuthenticated = authStore.isAuthenticated;

  if (to.meta.requiresAuth && !isAuthenticated) {
    return next({ name: 'login' });
  }

  if (to.name === 'login' && isAuthenticated) {
    return next({ name: 'profile' });
  }

  if (to.meta.requiresAdmin && !authStore.isAdmin) {
    return next({ name: 'profile' });
  }

  next();
});

export default router
