<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />

    <div
      class="min-h-[480px] rounded-2xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-white/[0.03]"
    >
      <div v-if="loading" class="py-10 text-center text-gray-500 dark:text-gray-400">Loading...</div>

      <div v-else-if="error" class="py-10 text-center text-error-500">{{ error }}</div>

      <div v-else-if="requests.length === 0" class="py-10 text-center text-gray-500 dark:text-gray-400">
        No requests yet.
      </div>

      <div v-else class="space-y-4">
        <div
          v-for="r in requests"
          :key="r.id"
          class="rounded-xl border border-gray-200 p-4 dark:border-gray-800"
        >
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="flex items-center gap-3">
              <div class="flex h-10 w-10 items-center justify-center rounded-full bg-brand-500 text-sm font-semibold text-white">
                {{ initials(r.student_name) }}
              </div>
              <div>
                <p class="text-sm font-semibold text-gray-800 dark:text-white/90">{{ r.student_name }}</p>
                <a
                  :href="`mailto:${r.student_email}`"
                  class="text-xs text-gray-500 hover:underline dark:text-gray-400"
                >
                  {{ r.student_email }}
                </a>
              </div>
            </div>

            <div class="flex items-center gap-3">
              <span class="text-xs text-gray-400">{{ formatTime(r.created_at) }}</span>
              <span
                class="rounded-full px-2.5 py-0.5 text-xs font-medium"
                :class="r.status === 'New'
                  ? 'bg-orange-50 text-orange-600 dark:bg-orange-500/15 dark:text-orange-400'
                  : 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'"
              >
                {{ r.status }}
              </span>
            </div>
          </div>

          <p class="mt-3 whitespace-pre-wrap break-words text-sm text-gray-700 dark:text-gray-300">
            {{ r.message }}
          </p>

          <div class="mt-3 flex gap-4">
            <a
              :href="`mailto:${r.student_email}?subject=Re: your request on CampusConnect AI`"
              class="text-sm font-medium text-brand-500 hover:text-brand-600"
            >
              Reply by email
            </a>
            <button
              v-if="r.status === 'New'"
              @click="markRead(r)"
              class="text-sm font-medium text-gray-500 hover:text-gray-700 dark:text-gray-400"
            >
              Mark as read
            </button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from "vue";
import PageBreadcrumb from "@/components/common/PageBreadcrumb.vue";
import AdminLayout from "@/components/layout/AdminLayout.vue";

const currentPageTitle = ref("Request");
const API_BASE = "http://127.0.0.1:5000";

const requests = ref([]);
const loading = ref(true);
const error = ref("");

function initials(name = "") {
  return name.split(" ").filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join("") || "?";
}

function formatTime(iso) {
  return new Date(iso).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
}

async function fetchRequests() {
  try {
    const res = await fetch(`${API_BASE}/api/expert/requests`, { credentials: "include" });
    const data = await res.json();
    if (data.success) {
      requests.value = data.data;
    } else {
      error.value = data.error || "Could not load requests.";
    }
  } catch (e) {
    error.value = "Unable to connect to the server.";
  } finally {
    loading.value = false;
  }
}

async function markRead(r) {
  try {
    const res = await fetch(`${API_BASE}/api/expert/requests/${r.id}/read`, {
      method: "PUT",
      credentials: "include",
    });
    const data = await res.json();
    if (data.success) r.status = "Read";
  } catch (e) {
    /* ignore */
  }
}

onMounted(fetchRequests);
</script>