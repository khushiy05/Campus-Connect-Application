import {
  GridIcon,
  ListIcon,
  TableIcon,
  PageIcon,
  UserCircleIcon,
} from "../icons";

// Add a new page here ONLY — sidebar + router both update automatically.
// For a top-level item: icon, name, path, component
// For a dropdown item (like Admin): icon, name, subItems: [{ name, path, component }]
const menuConfig = [
  {
    title: "Menu",
    items: [
      {
        icon: GridIcon,
        name: "Dashboard",
        path: "/",
        component: () => import("../views/Ecommerce.vue"),
      },
      {
        icon: ListIcon,
        name: "Enquiry",
        path: "/enquiry",
        component: () => import("../views/Others/Enquiry.vue"),
      },
      {
        icon: TableIcon,
        name: "Campus Registration",
        path: "/campus-registration",
        component: () => import("../views/Others/CampusRegistration.vue"),
      },
      {
        name: "Admin",
        icon: PageIcon,
        subItems: [
          {
            name: "Expertise",
            path: "/expertise",
            component: () => import("../views/Others/Expertise.vue"),
          },
          {
            name: "Invite",
            path: "/invite",
            component: () => import("../views/Others/Invite.vue"),
          },
          {
            name: "Advertisement",
            path: "/advertisement",
            component: () => import("../views/Others/Advertisement.vue"),
          },
          {
            name: "Create Add",
            path: "/create-add",
            component: () => import("../views/Others/CreateAdd.vue"),
          },
          {
            name: "Internship",
            path: "/internship",
            component: () => import("../views/Others/Internship.vue"),
          },
          {
            name: "RojgarSetu",
            path: "/rojgarsetu",
            component: () => import("../views/Others/RojgarSetu.vue"),
          },
          {
            name: "Add News",
            path: "/add-news",
            component: () => import("../views/Others/AddNews.vue"),
          },
          {
        icon: PageIcon,
        name: "Services",
        path: "/services",
        component: () => import("../views/Others/Services.vue"),
      },
        ],
      },
      {
        name: "Student Panel",
        icon: UserCircleIcon,
        subItems: [
          {
            name: "Register Student",
            path: "/register-student",
            component: () => import("../views/Others/RegisterStudent.vue"),
          },
        ],
      },
      {
        icon: UserCircleIcon,
        name: "Expert Panel",
        path: "/expert-panel",
        component: () => import("../views/Others/ExpertPanel.vue"),
      },
      {
        icon: ListIcon,
        name: "Quick Wash",
        path: "/quick-wash",
        component: () => import("../views/Others/quickwash.vue"),
      },
      
    ],
  },
];

export default menuConfig;