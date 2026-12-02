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
        name: "Connect",
        path: "/connect",
        component: () => import("../views/Others/Connect.vue"),
      },
    ],
  },
];

export default menuConfig;