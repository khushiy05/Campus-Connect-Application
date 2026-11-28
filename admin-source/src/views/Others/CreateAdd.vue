<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />
    <div class="space-y-5 sm:space-y-6">
      <ComponentCard title="Advertisement">
        <div class="p-6">
          <h4 class="mb-6 text-lg font-semibold text-gray-800 dark:text-white/90">
            Create Add
          </h4>

          <form @submit.prevent="submitForm" class="grid grid-cols-1 gap-y-5">

            <!-- College Logo -->
            <div>
              <label class="mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-300">
                College Logo
              </label>
              <input
                ref="logoInputRef"
                type="file"
                accept="image/*"
                required
                @change="handleLogoChange"
                class="w-full rounded-lg border border-gray-300 bg-transparent px-4 py-2.5 text-sm text-gray-800 outline-none focus:border-primary dark:border-gray-700 dark:text-white file:mr-4 file:rounded-md file:border-0 file:bg-orange-50 file:px-3 file:py-1.5 file:text-sm file:font-medium file:text-orange-600 hover:file:bg-orange-100"
              />
              <img
                v-if="logoPreview"
                :src="logoPreview"
                alt="Logo preview"
                class="mt-3 h-16 w-16 rounded-full border border-gray-200 object-contain dark:border-gray-700"
              />
            </div>

            <!-- Organization Name -->
            <div>
              <label class="mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-300">
                Organization Name
              </label>
              <input
                v-model="form.organizationName"
                type="text"
                placeholder="Enter college / organization name"
                required
                class="w-full rounded-lg border border-gray-300 bg-transparent px-4 py-2.5 text-sm text-gray-800 outline-none focus:border-primary dark:border-gray-700 dark:text-white"
              />
            </div>

            <!-- Description -->
            <div>
              <label class="mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-300">
                Short Description
              </label>
              <textarea
                v-model="form.description"
                rows="3"
                maxlength="200"
                placeholder="Enter a short description"
                required
                class="w-full rounded-lg border border-gray-300 bg-transparent px-4 py-2.5 text-sm text-gray-800 outline-none focus:border-primary dark:border-gray-700 dark:text-white"
              ></textarea>
              <p class="mt-1 text-xs text-gray-400">
                {{ form.description.length }}/200 characters
              </p>
            </div>

            <!-- Visit Link -->
            <div>
              <label class="mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-300">
                Visit Link
              </label>
              <input
                v-model="form.visitLink"
                type="url"
                placeholder="https://example.com"
                required
                class="w-full rounded-lg border border-gray-300 bg-transparent px-4 py-2.5 text-sm text-gray-800 outline-none focus:border-primary dark:border-gray-700 dark:text-white"
              />
            </div>

            <!-- Buttons -->
            <div class="flex gap-3 pt-2">
              <button
                type="submit"
                :disabled="submitting"
                class="rounded-lg bg-orange-500 px-6 py-2.5 text-sm font-medium text-white hover:bg-orange-600 disabled:opacity-60"
              >
                {{ submitting ? 'Submitting...' : 'Submit' }}
              </button>
              <button
                type="button"
                @click="showTable = !showTable"
                class="rounded-lg bg-gray-800 px-6 py-2.5 text-sm font-medium text-white hover:bg-gray-900 dark:bg-gray-700 dark:hover:bg-gray-600"
              >
                {{ showTable ? 'Hide' : 'Show' }}
              </button>
            </div>

            <p v-if="statusMessage" class="text-sm" :class="statusOk ? 'text-green-600' : 'text-red-600'">
              {{ statusMessage }}
            </p>

          </form>
        </div>

        <!-- Submitted Ads Table -->
        <div v-if="showTable" class="border-t border-gray-100 p-6 dark:border-gray-800">
          <h4 class="mb-4 text-base font-semibold text-gray-800 dark:text-white/90">
            Submitted Ads ({{ adsList.length }})
          </h4>

          <div v-if="!adsList.length" class="py-6 text-center text-sm text-gray-400">
            No ads created yet.
          </div>

          <div v-else class="overflow-x-auto">
            <table class="w-full min-w-[700px] text-left text-sm">
              <thead>
                <tr class="border-b border-gray-200 text-gray-500 dark:border-gray-700 dark:text-gray-400">
                  <th class="px-3 py-2 font-medium">Logo</th>
                  <th class="px-3 py-2 font-medium">Organization</th>
                  <th class="px-3 py-2 font-medium">Description</th>
                  <th class="px-3 py-2 font-medium">Link</th>
                  <th class="px-3 py-2 font-medium"></th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="item in adsList"
                  :key="item.AdId"
                  class="border-b border-gray-100 text-gray-700 dark:border-gray-800 dark:text-gray-300"
                >
                  <td class="px-3 py-2">
                    <img
                      v-if="item.LogoPath"
                      :src="`${API_BASE}/static/${item.LogoPath}`"
                      :alt="item.OrganizationName"
                      class="h-10 w-10 rounded-full border border-gray-200 object-contain dark:border-gray-700"
                    />
                    <span v-else class="text-gray-400">—</span>
                  </td>
                  <td class="px-3 py-2">{{ item.OrganizationName }}</td>
                  <td class="px-3 py-2 max-w-[300px] truncate" :title="item.Description">
                    {{ item.Description }}
                  </td>
                  <td class="px-3 py-2">
                    <a
                      v-if="item.VisitLink"
                      :href="item.VisitLink"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="text-orange-500 hover:underline"
                    >
                      Visit
                    </a>
                    <span v-else class="text-gray-400">—</span>
                  </td>
                  <td class="px-3 py-2">
                    <button
                      type="button"
                      @click="removeAd(item.AdId)"
                      class="text-xs font-medium text-red-500 hover:underline"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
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

const currentPageTitle = ref("Create Add");

// Base URL of the Flask API (Vite runs on :5173, Flask on :5000)
const API_BASE = "http://127.0.0.1:5000";

const form = ref({
  organizationName: "",
  description: "",
  visitLink: "",
});

const selectedLogo = ref(null);
const logoPreview = ref("");
const logoInputRef = ref(null);

function handleLogoChange(event) {
  const file = event.target.files[0] || null;
  selectedLogo.value = file;
  if (logoPreview.value) URL.revokeObjectURL(logoPreview.value);
  logoPreview.value = file ? URL.createObjectURL(file) : "";
}

const adsList = ref([]);
const showTable = ref(false);
const submitting = ref(false);
const statusMessage = ref("");
const statusOk = ref(false);

async function fetchAds() {
  try {
    const res = await fetch(`${API_BASE}/api/ads`);
    const result = await res.json();

    if (result.success) {
      adsList.value = result.data;
    } else {
      console.error("Could not load ads:", result.error);
    }
  } catch (err) {
    console.error("Failed to load ads:", err);
  }
}

async function submitForm() {
  if (!selectedLogo.value) {
    statusOk.value = false;
    statusMessage.value = "Please select a college logo.";
    return;
  }

  submitting.value = true;
  statusMessage.value = "";

  try {
    const formData = new FormData();
    formData.append("organization_name", form.value.organizationName);
    formData.append("description", form.value.description);
    formData.append("visit_link", form.value.visitLink);
    formData.append("logo", selectedLogo.value);

    // Do NOT set Content-Type manually; the browser adds the multipart boundary.
    const res = await fetch(`${API_BASE}/api/ads`, {
      method: "POST",
      body: formData,
    });

    const result = await res.json();

    if (!result.success) {
      statusOk.value = false;
      statusMessage.value = result.error || "Something went wrong.";
      return;
    }

    statusOk.value = true;
    statusMessage.value = "Ad created successfully!";

    // Reset form
    form.value.organizationName = "";
    form.value.description = "";
    form.value.visitLink = "";
    selectedLogo.value = null;
    if (logoPreview.value) URL.revokeObjectURL(logoPreview.value);
    logoPreview.value = "";
    if (logoInputRef.value) logoInputRef.value.value = "";

    await fetchAds();

  } catch (err) {
    statusOk.value = false;
    statusMessage.value = "Could not connect to server.";
    console.error(err);
  } finally {
    submitting.value = false;
  }
}

async function removeAd(id) {
  if (!confirm("Delete this ad?")) return;
  try {
    const res = await fetch(`${API_BASE}/api/ads/${id}`, {
      method: "DELETE",
    });
    const result = await res.json();
    if (result.success) {
      adsList.value = adsList.value.filter((a) => a.AdId !== id);
    } else {
      alert(result.error || "Could not delete.");
    }
  } catch (err) {
    console.error(err);
    alert("Could not connect to server.");
  }
}

onMounted(() => {
  fetchAds();
});
</script>