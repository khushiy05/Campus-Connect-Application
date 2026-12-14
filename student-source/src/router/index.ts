import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import menuConfig from '../config/menuConfig'
import { useStudentSession } from '../composables/useStudentSession'

const LOGIN_URL = 'http://127.0.0.1:5000/login.html'

function flattenMenuRoutes(groups: any[]): RouteRecordRaw[] {
  const routes: RouteRecordRaw[] = []
  groups.forEach((group) => {
    group.items.forEach((item: any) => {
      if (item.subItems) {
        item.subItems.forEach((sub: any) => {
          routes.push({
            path: sub.path,
            name: sub.name,
            component: sub.component,
            meta: { title: sub.name },
          })
        })
      } else if (item.path) {
        routes.push({
          path: item.path,
          name: item.name,
          component: item.component,
          meta: { title: item.name },
        })
      }
    })
  })
  return routes
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, from, savedPosition) {
    return savedPosition || { left: 0, top: 0 }
  },
  routes: [
    ...flattenMenuRoutes(menuConfig),
    {
      path: '/profile',
      name: 'Profile',
      component: () => import('../views/Others/UserProfile.vue'),
      meta: {
        title: 'Profile',
      },
    },
        {
      path: '/urbanwash',
      name: 'UrbanWash',
      component: () => import('../views/Others/UrbanWash.vue'),
      meta: {
        title: 'UrbanWash',
      },
    },
    {
      path: '/form-elements',
      name: 'Form Elements',
      component: () => import('../views/Forms/FormElements.vue'),
      meta: {
        title: 'Form Elements',
      },
    },
    {
      path: "/mess-tiffin",
      name: "MessTiffinList",
      component: () => import("@/views/Others/MessTiffinList.vue")
    },
    {
      path: "/hostel-near-me",
      name: "HostelList",
      component: () => import("@/views/Others/HostelList.vue")
    },
    {
      path: "/vehicle-rental",
      name: "VehicleList",
      component: () => import("@/views/Others/VehicleList.vue")
    },
    {
      path: "/library-locator",
      name: "LibraryList",
      component: () => import("@/views/Others/LibraryList.vue")
    },
    {
      path: '/basic-tables',
      name: 'Basic Tables',
      component: () => import('../views/Tables/BasicTables.vue'),
      meta: {
        title: 'Basic Tables',
      },
    },
    {
      path: '/line-chart',
      name: 'Line Chart',
      component: () => import('../views/Chart/LineChart/LineChart.vue'),
    },
    {
      path: '/bar-chart',
      name: 'Bar Chart',
      component: () => import('../views/Chart/BarChart/BarChart.vue'),
    },
    {
      path: '/alerts',
      name: 'Alerts',
      component: () => import('../views/UiElements/Alerts.vue'),
      meta: {
        title: 'Alerts',
      },
    },
    {
      path: '/avatars',
      name: 'Avatars',
      component: () => import('../views/UiElements/Avatars.vue'),
      meta: {
        title: 'Avatars',
      },
    },
    {
      path: '/badge',
      name: 'Badge',
      component: () => import('../views/UiElements/Badges.vue'),
      meta: {
        title: 'Badge',
      },
    },

    {
      path: '/buttons',
      name: 'Buttons',
      component: () => import('../views/UiElements/Buttons.vue'),
      meta: {
        title: 'Buttons',
      },
    },

    {
      path: '/images',
      name: 'Images',
      component: () => import('../views/UiElements/Images.vue'),
      meta: {
        title: 'Images',
      },
    },
    {
      path: '/videos',
      name: 'Videos',
      component: () => import('../views/UiElements/Videos.vue'),
      meta: {
        title: 'Videos',
      },
    },
    {
      path: '/blank',
      name: 'Blank',
      component: () => import('../views/Pages/BlankPage.vue'),
      meta: {
        title: 'Blank',
      },
    },

    {
      path: '/error-404',
      name: '404 Error',
      component: () => import('../views/Errors/FourZeroFour.vue'),
      meta: {
        title: '404 Error',
      },
    },

    {
      path: '/signin',
      name: 'Signin',
      component: () => import('../views/Auth/Signin.vue'),
      meta: {
        title: 'Signin',
      },
    },
    {
      path: '/signup',
      name: 'Signup',
      component: () => import('../views/Auth/Signup.vue'),
      meta: {
        title: 'Signup',
      },
    },
  ],
})

// Pages that never need a student session.
const PUBLIC_PATHS = ['/signin', '/signup', '/error-404']

router.beforeEach(async (to, from, next) => {
  document.title = 'STUDENT'

  if (PUBLIC_PATHS.includes(to.path)) return next()

  const { loadStudentSession, loggedIn, hasCollege } = useStudentSession()
  await loadStudentSession()

  // Not logged in (or blocked / not approved) -> back to the Flask login page.
  if (!loggedIn.value) {
    window.location.href = LOGIN_URL
    return next(false)
  }

  // Logged in but no college yet -> only the Profile page is allowed.
  if (!hasCollege.value && to.path !== '/profile') {
    return next('/profile')
  }

  next()
})

export default router