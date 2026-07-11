<template>
  <div class="trekker-dashboard-container">
    <div class="dash-header">
      <div>
        <h1 class="section-title" style="font-size:1.6rem;">🧭 Trekker Dashboard</h1>
        <p style="color:var(--text-secondary);font-size:0.9rem;margin-top:4px;">Explore trails, manage bookings, and update your profile.</p>
      </div>
    </div>

    <!-- Navigation Tabs -->
    <div class="tma-tabs tabs-full mb-4">
      <button class="tma-tab" :class="{ active: activeTab === 'browse' }" @click="activeTab = 'browse'">Explore Trails</button>
      <button class="tma-tab" :class="{ active: activeTab === 'bookings' }" @click="activeTab = 'bookings'; loadBookings()">My Bookings</button>
      <button class="tma-tab" :class="{ active: activeTab === 'profile' }" @click="activeTab = 'profile'">Profile</button>
    </div>

    <div>
      <!-- Browse Treks Pane -->
      <div v-show="activeTab === 'browse'">
        <!-- Filters Bar -->
        <div class="filter-bar">
          <div class="filter-group">
            <label class="filter-label">Location</label>
            <input type="text" v-model="filters.location" class="tma-input" placeholder="e.g. Himalayas">
          </div>
          <div class="filter-group">
            <label class="filter-label">Difficulty</label>
            <select v-model="filters.difficulty" class="tma-select">
              <option value="">All levels</option>
              <option value="Easy">Easy</option>
              <option value="Moderate">Moderate</option>
              <option value="Hard">Hard</option>
            </select>
          </div>
          <div class="filter-group">
            <label class="filter-label">Duration (days)</label>
            <input type="number" v-model="filters.duration_days" class="tma-input" placeholder="e.g. 7">
          </div>
          <div class="filter-group">
            <label class="filter-label">Start date</label>
            <input type="date" v-model="filters.start_date" class="tma-input">
          </div>
          <div class="filter-group" style="justify-content:flex-end;">
            <button @click="applyFilters" class="btn-tma btn-primary-tma" style="margin-top:auto;">Apply</button>
          </div>
        </div>

        <!-- Trek List Cards -->
        <div class="row g-4">
          <div class="col-md-4 col-sm-6" v-for="t in openTreks" :key="t.id">
            <TrekCard :trek="t" @book="openBookingModal" />
          </div>
          <div v-if="openTreks.length === 0" class="col-12 text-center py-5">
            <span class="text-white-50">No trails match the selected criteria.</span>
          </div>
        </div>
      </div>

      <!-- My Bookings Pane -->
      <div v-show="activeTab === 'bookings'">
        <div class="section-header">
          <span class="section-title">📋 Expedition Logs</span>
          <button @click="exportHistory" class="btn-tma btn-outline-tma">Export History</button>
        </div>

        <div class="tma-table-wrap">
          <table class="tma-table">
            <thead>
              <tr>
                <th>Trek</th>
                <th>Location</th>
                <th>Schedule</th>
                <th>Booked On</th>
                <th>Status</th>
                <th>Payment</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings" :key="b.id">
                <td style="font-weight:600;">{{ b.trek_name }}</td>
                <td>{{ b.location }}</td>
                <td style="font-size:0.82rem;">{{ b.start_date }} → {{ b.end_date }}</td>
                <td style="font-size:0.82rem;">{{ b.booking_date }}</td>
                <td>
                  <span class="badge-tma" :class="b.booking_status === 'Booked' ? 'badge-booked' : b.booking_status === 'Completed' ? 'badge-completed' : 'badge-cancelled'">
                    {{ b.booking_status }}
                  </span>
                </td>
                <td>
                  <span class="badge-tma" :class="b.payment_status === 'Paid' ? 'badge-open' : b.payment_status === 'Pending' ? 'badge-pending' : 'badge-cancelled'">
                    {{ b.payment_status }}
                  </span>
                </td>
                <td>
                  <button v-if="b.booking_status === 'Booked'" @click="cancelBooking(b.id)" class="btn-tma btn-danger-tma" style="padding:5px 12px;font-size:0.8rem;">
                    Cancel
                  </button>
                  <span v-else style="color:var(--text-muted);">—</span>
                </td>
              </tr>
              <tr v-if="bookings.length === 0">
                <td colspan="7" class="empty-state" style="padding:40px;">No booking records yet.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Profile Pane -->
      <div v-show="activeTab === 'profile'" class="profile-grid">
        <div class="tma-card">
          <h5 class="section-title" style="margin-bottom:20px;">Update Profile</h5>
          <form @submit.prevent="updateProfile">
            <div class="tma-form-group">
              <label class="tma-label">Full Name</label>
              <input type="text" class="tma-input" v-model="profileForm.name" required>
            </div>
            <div class="tma-form-group">
              <label class="tma-label">Phone Number</label>
              <input type="text" class="tma-input" v-model="profileForm.phone" placeholder="+1 234 567 8900">
            </div>
            <button type="submit" class="btn-tma btn-primary-tma">Save Changes</button>
          </form>
        </div>
        <div class="tma-card">
          <h5 class="section-title" style="margin-bottom:20px;">Change Password</h5>
          <form @submit.prevent="resetPassword">
            <div class="tma-form-group">
              <label class="tma-label">Email</label>
              <input type="email" class="tma-input" v-model="passwordResetForm.email" disabled>
            </div>
            <div class="tma-form-group">
              <label class="tma-label">New Password</label>
              <input type="password" class="tma-input" v-model="passwordResetForm.new_password" required placeholder="Minimum 6 characters">
            </div>
            <button type="submit" class="btn-tma btn-outline-tma">Update Password</button>
          </form>
        </div>
      </div>
    </div>

    <!-- Booking Confirmation Modal -->
    <div v-if="showBookingModal" class="tma-modal-overlay" @click.self="showBookingModal = false">
      <div class="tma-modal">
        <div class="tma-modal-header">
          <h5>Confirm Booking</h5>
          <button class="btn-close-tma" @click="showBookingModal = false">✕</button>
        </div>
        <form @submit.prevent="confirmBooking">
          <div class="tma-modal-body">
            <p style="font-size:0.9rem;color:var(--text-secondary);margin-bottom:16px;">
              Booking <strong style="color:var(--text-primary);">{{ selectedTrek?.trek_name }}</strong>
              <span v-if="selectedTrek?.location"> — {{ selectedTrek.location }}</span>
            </p>
            <div class="tma-form-group">
              <label class="tma-label">Remarks / Special Requests</label>
              <textarea class="tma-input" rows="3" v-model="bookingRemarks" placeholder="Dietary needs, medical info, notes..." style="resize:vertical;"></textarea>
            </div>
          </div>
          <div style="padding:16px 24px;border-top:1px solid var(--dark-border);display:flex;gap:10px;justify-content:flex-end;">
            <button type="button" class="btn-tma btn-outline-tma" @click="showBookingModal = false">Cancel</button>
            <button type="submit" class="btn-tma btn-primary-tma">Confirm Booking</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, reactive } from 'vue';
import api from '../services/api';
import store from '../store';
import TrekCard from '../components/trek/TrekCard.vue';

export default {
  components: { TrekCard },
  setup() {
    const activeTab = ref('browse');
    const openTreks = ref([]);
    const bookings = ref([]);
    const selectedTrek = ref(null);
    const bookingRemarks = ref('');
    const showBookingModal = ref(false);

    const filters = reactive({
      location: '',
      difficulty: '',
      duration_days: '',
      start_date: ''
    });

    const profileForm = reactive({
      name: store.state.user?.name || '',
      phone: store.state.user?.phone || ''
    });

    const passwordResetForm = reactive({
      email: store.state.user?.email || '',
      new_password: ''
    });

    const loadOpenTreks = async () => {
      try {
        const params = {};
        if (filters.location) params.location = filters.location;
        if (filters.difficulty) params.difficulty = filters.difficulty;
        if (filters.duration_days) params.duration_days = filters.duration_days;
        if (filters.start_date) params.start_date = filters.start_date;

        const res = await api.get('/api/treks', { params });
        openTreks.value = res.data;
      } catch (err) {
        console.error("Error loading open treks", err);
      }
    };

    const loadBookings = async () => {
      try {
        const res = await api.get('/api/trekker/bookings');
        bookings.value = res.data;
      } catch (err) {
        console.error("Error loading bookings", err);
      }
    };

    const applyFilters = () => {
      loadOpenTreks();
    };

    const openBookingModal = (trek) => {
      selectedTrek.value = trek;
      bookingRemarks.value = '';
      showBookingModal.value = true;
    };

    const confirmBooking = async () => {
      try {
        await api.post(`/api/trekker/book/${selectedTrek.value.id}`, {
          remarks: bookingRemarks.value
        });
        window.triggerToast("Booking successful!", "success");
        showBookingModal.value = false;
        loadOpenTreks().catch((refreshErr) => {
          console.error("Trekker dashboard refresh failed after booking", refreshErr);
        });
        loadBookings().catch((refreshErr) => {
          console.error("Trekker bookings refresh failed after booking", refreshErr);
        });
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Booking failed", "error");
      }
    };

    const cancelBooking = async (id) => {
      if (!confirm("Are you sure you want to cancel this booking? Slot capacity will be restored.")) return;
      try {
        await api.post(`/api/trekker/cancel/${id}`);
        window.triggerToast("Booking cancelled successfully", "success");
        loadOpenTreks();
        loadBookings();
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Cancellation failed", "error");
      }
    };

    const updateProfile = async () => {
      try {
        await api.put('/api/trekker/profile', profileForm);
        store.updateUser(profileForm.name, profileForm.phone);
        window.triggerToast("Profile updated successfully", "success");
      } catch (err) {
        window.triggerToast("Failed to update profile", "error");
      }
    };

    const resetPassword = async () => {
      try {
        await api.post('/api/auth/reset-password', passwordResetForm);
        window.triggerToast("Password reset successfully", "success");
        passwordResetForm.new_password = '';
      } catch (err) {
        window.triggerToast("Failed to reset password", "error");
      }
    };

    const exportHistory = async () => {
      try {
        await api.post('/api/trekker/export-history');
        window.triggerToast("Export task triggered. You will be notified when download link is ready.", "success");
      } catch (err) {
        window.triggerToast("Failed to trigger export", "error");
      }
    };

    let pollInterval = null;

    onMounted(() => {
      loadOpenTreks();
      loadBookings();
      pollInterval = setInterval(() => {
        loadOpenTreks();
        loadBookings();
      }, 10000);
    });

    onBeforeUnmount(() => {
      if (pollInterval) {
        clearInterval(pollInterval);
      }
    });

    return {
      activeTab,
      openTreks,
      bookings,
      selectedTrek,
      bookingRemarks,
      showBookingModal,
      filters,
      profileForm,
      passwordResetForm,
      applyFilters,
      openBookingModal,
      confirmBooking,
      cancelBooking,
      updateProfile,
      resetPassword,
      exportHistory
    };
  }
};
</script>

<style scoped>
.dash-header {
  display: flex;
  align-items: flex-start;
  margin-bottom: 28px;
}

.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 20px;
}
</style>
