<template>
  <div class="p-5 mb-6 border border-gray-200 rounded-2xl dark:border-gray-800 lg:p-6">
    <h4 class="mb-2 text-lg font-semibold text-gray-800 dark:text-white/90">
      {{ profile?.name }}
    </h4>
    <div class="flex flex-col gap-1 xl:flex-row xl:items-center xl:gap-3">
      <p class="text-sm text-gray-500 dark:text-gray-400">{{ profile?.college_name }}</p>
      <div class="hidden h-3.5 w-px bg-gray-300 dark:bg-gray-700 xl:block"></div>
      <p class="text-sm text-gray-500 dark:text-gray-400">{{ profile?.city }}</p>
    </div>
  </div>
</template>

<script setup>
defineProps({
  profile: {
    type: Object,
    default: () => ({}),
  },
})
</script>