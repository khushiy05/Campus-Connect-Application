import { GridIcon, ChatIcon } from "../icons";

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
        icon: ChatIcon,
        name: "Request",
        path: "/request",
        component: () => import("../views/Others/Request.vue"),
      },
    ],
  },
];

export default menuConfig;