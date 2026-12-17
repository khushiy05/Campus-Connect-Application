<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />
    <div class="space-y-5 sm:space-y-6">
      <ComponentCard title="Expert Registrations">
        <div v-if="loading" class="py-10 text-center text-gray-500 dark:text-gray-400">
          Loading experts...
        </div>

        <div v-else-if="error" class="py-10 text-center text-error-500">
          {{ error }}
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-left">
            <thead>
              <tr class="border-b border-gray-100 dark:border-gray-800">
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">ID</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Name</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Email</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Mobile No.</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">City</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Domain</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Plan</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Expiry</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Status</th>
                <th class="px-4 py-3 text-sm font-medium text-gray-500 dark:text-gray-400">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="row in experts"
                :key="row.ID"
                class="border-b border-gray-100 dark:border-gray-800"
              >
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.ID }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.Name }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.Email }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.Mobile }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.City }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.Domain }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.PlanType }}</td>
                <td class="px-4 py-3 text-sm text-gray-700 dark:text-gray-300">{{ row.ExpiryDate }}</td>

                <!-- Status badge -->
                <td class="px-4 py-3 text-sm">
                  <span
                    v-if="row.Blocked"
                    class="px-3 py-1.5 rounded-md bg-error-50 text-error-600 text-xs font-medium"
                  >
                    Blocked
                  </span>
                  <span
                    v-else-if="!row.Approved"
                    class="px-3 py-1.5 rounded-md bg-warning-50 text-warning-600 text-xs font-medium"
                  >
                    Pending
                  </span>
                  <span
                    v-else-if="isExpired(row)"
                    class="px-3 py-1.5 rounded-md bg-gray-100 text-gray-600 text-xs font-medium dark:bg-gray-800 dark:text-gray-300"
                  >
                    Expired
                  </span>
                  <span
                    v-else
                    class="px-3 py-1.5 rounded-md bg-success-50 text-success-600 text-xs font-medium"
                  >
                    Approved
                  </span>
                </td>

                <!-- Actions -->
                <td class="px-4 py-3 text-sm">
                  <div class="flex items-center gap-2 flex-nowrap">
                    <!-- Pending: Approve -->
                    <button
                      v-if="!row.Approved && !row.Blocked"
                      @click="updateStatus(row.ID, 'approve')"
                      :disabled="busyId === row.ID"
                      class="px-2.5 py-1 rounded-md bg-success-500 text-white text-xs font-medium hover:bg-success-600 disabled:opacity-50 whitespace-nowrap"
                    >
                      {{ busyId === row.ID ? "Approving..." : "Approve" }}
                    </button>

                    <!-- Approved: Block -->
                    <button
                      v-else-if="row.Approved && !row.Blocked"
                      @click="updateStatus(row.ID, 'block')"
                      :disabled="busyId === row.ID"
                      class="px-2.5 py-1 rounded-md bg-error-500 text-white text-xs font-medium hover:bg-error-600 disabled:opacity-50 whitespace-nowrap"
                    >
                      {{ busyId === row.ID ? "Blocking..." : "Block" }}
                    </button>

                    <!-- Blocked: Unblock -->
                    <button
                      v-else-if="row.Blocked"
                      @click="updateStatus(row.ID, 'unblock')"
                      :disabled="busyId === row.ID"
                      class="px-2.5 py-1 rounded-md bg-gray-500 text-white text-xs font-medium hover:bg-gray-600 disabled:opacity-50 whitespace-nowrap"
                    >
                      {{ busyId === row.ID ? "Unblocking..." : "Unblock" }}
                    </button>

                    <button
                      @click="deleteExpert(row.ID)"
                      :disabled="busyId === row.ID"
                      class="px-2.5 py-1 rounded-md bg-gray-200 text-gray-700 text-xs font-medium hover:bg-gray-300 disabled:opacity-50 dark:bg-gray-700 dark:text-gray-200 dark:hover:bg-gray-600 whitespace-nowrap"
                    >
                      {{ busyId === row.ID ? "Deleting..." : "Delete" }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>

          <div v-if="experts.length === 0" class="py-10 text-center text-gray-500 dark:text-gray-400">
            No experts yet.
          </div>
        </div>
      </ComponentCard>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from "vue";
import PageBreadcrumb from "@/components/common/PageBreadcrumb.vue";
import AdminLayout from "@/components/layout/AdminLayout.vue";
import ComponentCard from "@/components/common/ComponentCard.vue";

const currentPageTitle = ref("Expert Panel");

const experts = ref([]);
const loading = ref(true);
const error = ref(null);
const busyId = ref(null);

onMounted(async () => {
  try {
    const res = await fetch("http://127.0.0.1:5000/api/experts");
    const data = await res.json();

    if (data.success) {
      experts.value = data.data;
    } else {
      error.value = data.error || "Failed to load experts.";
    }
  } catch (e) {
    error.value = "Unable to connect to the server.";
  } finally {
    loading.value = false;
  }
});

function isExpired(row) {
  if (!row.ExpiryDate) return false;
  return new Date(row.ExpiryDate) < new Date();
}

async function updateStatus(id, action) {
  busyId.value = id;
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/experts/${id}/${action}`, {
      method: "PUT",
    });
    const data = await res.json();

if (data.success) {
  const row = experts.value.find((r) => r.ID === id);
  if (row) {
    if (action === "approve") {
      row.Approved = true;
      row.Blocked = false;
    } else if (action === "block") {
      row.Blocked = true;
    } else if (action === "unblock") {
      row.Blocked = false;
    }
  }

  // Show email status after approval
  if (action === "approve") {
    alert(
      data.email_sent === false
        ? "Approved, but the email could not be sent. Check the server logs."
        : "Approved. Login details have been emailed."
    );
  }

} else {
      alert(data.error || `Failed to ${action} expert.`);
    }
  } catch (e) {
    alert("Unable to connect to the server.");
  } finally {
    busyId.value = null;
  }
}

async function deleteExpert(id) {
  if (!confirm("Delete this expert permanently? This cannot be undone.")) return;

  busyId.value = id;
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/experts/${id}`, {
      method: "DELETE",
    });
    const data = await res.json();

    if (data.success) {
      experts.value = experts.value.filter((r) => r.ID !== id);
    } else {
      alert(data.error || "Failed to delete expert.");
    }
  } catch (e) {
    alert("Unable to connect to the server.");
  } finally {
    busyId.value = null;
  }
}
</script>