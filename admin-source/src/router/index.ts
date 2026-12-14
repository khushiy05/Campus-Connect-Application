import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import menuConfig from '../config/menuConfig'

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
      path: '/mess-tiffin',
      name: 'Mess Tiffin',
      component: () => import('../views/Others/MessTiffin.vue'),
      meta: {
        title: 'Mess & Tiffin Finder',
      },
    },
    {
      path: '/hostel-near-me',
      name: 'Hostel Near Me',
      component: () => import('../views/Others/HostelAdmin.vue'),
      meta: {
        title: 'Hostel Near Me',
      },
    },
        {
      path: '/library-locator',
      name: 'Library Locator',
      component: () => import('../views/Others/LibraryAdmin.vue'),
      meta: {
        title: 'Library Locator',
      },
    },
    {
      path: '/vehicle-rental',
      name: 'Vehicle Rental',
      component: () => import('../views/Others/VehicleAdmin.vue'),
      meta: {
        title: 'Vehicle Rental',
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

export default router

router.beforeEach((to, from, next) => {
  document.title = 'ADMIN'
  next()
})