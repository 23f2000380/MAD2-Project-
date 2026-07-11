<template>
  <div class="staff-dashboard-container">
    <div class="row mb-4">
      <div class="col">
        <h1 class="fw-bold text-gradient text-uppercase">Staff Portal</h1>
        <p class="text-white-50">Manage your assigned trekking expeditions, update booking slots, and review participants.</p>
      </div>
    </div>

    <!-- Assigned Treks List -->
    <div class="row g-4">
      <div class="col-md-6" v-for="t in assignedTreks" :key="t.id">
        <div class="card bg-glass text-light border border-secondary shadow-lg rounded-4 overflow-hidden h-100">
          <div class="card-header bg-dark-light border-bottom border-secondary p-3 d-flex justify-content-between align-items-center">
            <h5 class="mb-0 fw-bold text-info text-truncate" style="max-width: 70%;">{{ t.trek_name }}</h5>
            <span :class="['badge rounded-pill', t.status === 'Open' ? 'bg-success' : t.status === 'Pending' ? 'bg-warning' : t.status === 'Completed' ? 'bg-info' : 'bg-secondary']">
              {{ t.status }}
            </span>
          </div>
          <div class="card-body p-3">
            <p class="text-white-50 fs-7 mb-3">{{ t.description || 'No description provided.' }}</p>
            
            <div class="row g-2 mb-3 fs-7 border-bottom border-dark pb-2">
              <div class="col-6"><strong>Location:</strong> <span class="text-light">{{ t.location }}</span></div>
              <div class="col-6"><strong>Duration:</strong> <span class="text-light">{{ t.duration_days }} Days</span></div>
              <div class="col-12 mt-2"><strong>Dates:</strong> <span class="text-warning">{{ t.start_date }} to {{ t.end_date }}</span></div>
            </div>

            <!-- Slots Capacity Progress Bar -->
            <div class="mb-4">
              <div class="d-flex justify-content-between mb-1 fs-7">
                <span class="text-white-50">Booking Capacity (Booked / Total)</span>
                <span class="text-light font-monospace">{{ t.total_slots - t.available_slots }} / {{ t.total_slots }}</span>
              </div>
              <div class="progress bg-dark rounded-pill" style="height: 10px;">
                <div class="progress-bar progress-bar-striped progress-bar-animated bg-gradient" role="progressbar" :style="{ width: ((t.total_slots - t.available_slots) / t.total_slots * 100) + '%' }"></div>
              </div>
            </div>

            <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center">
              <div class="d-flex gap-2">
                <button @click="openParticipantsModal(t)" class="btn btn-outline-info btn-sm rounded-pill px-3" data-bs-toggle="modal" data-bs-target="#participantsModal">
                  View Participants ({{ t.participant_count }})
                </button>
                <button @click="openSlotsModal(t)" class="btn btn-outline-warning btn-sm rounded-pill px-3" data-bs-toggle="modal" data-bs-target="#slotsModal">
                  Edit Slots
                </button>
              </div>

              <!-- Quick Status Updates -->
              <div class="d-flex gap-2">
                <button @click="changeStatus(t.id, 'Open')" v-if="t.status === 'Approved' || t.status === 'Closed'" class="btn btn-success btn-sm rounded-pill px-3">
                  Start/Open
                </button>
                <button @click="changeStatus(t.id, 'Completed')" v-if="t.status === 'Open'" class="btn btn-primary btn-sm rounded-pill px-3">
                  Complete
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="assignedTreks.length === 0" class="col-12">
        <div class="card bg-glass text-center py-5 border border-secondary rounded-4">
          <h5 class="text-white-50 mb-0">You have no treks assigned to you at the moment.</h5>
        </div>
      </div>
    </div>

    <!-- Participant List Modal -->
    <div class="modal fade" id="participantsModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content bg-dark border-secondary text-light">
          <div class="modal-header border-secondary">
            <h5 class="modal-title fw-bold text-gradient">Expedition Participants - {{ selectedTrek?.trek_name }}</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body p-3 overflow-auto" style="max-height: 400px;">
            <table class="table table-dark table-hover table-borderless align-middle mb-0 text-white-50 fs-7">
              <thead>
                <tr class="border-bottom border-secondary">
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Booking Date</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="p in participants" :key="p.booking_id">
                  <td class="text-light fw-bold">{{ p.name }}</td>
                  <td>{{ p.email }}</td>
                  <td>{{ p.phone || 'N/A' }}</td>
                  <td>{{ p.booking_date }}</td>
                  <td>
                    <span :class="['badge rounded-pill', p.booking_status === 'Booked' ? 'bg-success' : p.booking_status === 'Completed' ? 'bg-info' : 'bg-danger']">
                      {{ p.booking_status }}
                    </span>
                  </td>
                </tr>
                <tr v-if="participants.length === 0">
                  <td colspan="5" class="text-center py-4 text-white-50">No bookings recorded for this trail.</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="modal-footer border-secondary">
            <button type="button" class="btn btn-outline-secondary rounded-pill" data-bs-dismiss="modal">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Edit Slots Modal -->
    <div class="modal fade" id="slotsModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered modal-sm">
        <div class="modal-content bg-dark border-secondary text-light">
          <div class="modal-header border-secondary">
            <h5 class="modal-title fw-bold text-gradient">Edit Available Slots</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="updateSlots">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Available Slots Count</label>
                <input type="number" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="slotsForm.available_slots" required min="0" :max="selectedTrek?.total_slots">
                <div class="form-text fs-8 text-white-50 mt-1">Cannot exceed total trail capacity of {{ selectedTrek?.total_slots }} slots.</div>
              </div>
            </div>
            <div class="modal-footer border-secondary">
              <button type="button" class="btn btn-outline-secondary rounded-pill" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary rounded-pill px-3">Update</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, reactive } from 'vue';
import api from '../services/api';

export default {
  setup() {
    const assignedTreks = ref([]);
    const selectedTrek = ref(null);
    const participants = ref([]);

    const slotsForm = reactive({
      available_slots: 0
    });

    const fetchAssignedTreks = async () => {
      try {
        const res = await api.get('/api/staff/treks');
        assignedTreks.value = res.data;
      } catch (err) {
        console.error("Error loading assigned treks", err);
      }
    };

    const openParticipantsModal = async (trek) => {
      selectedTrek.value = trek;
      participants.value = [];
      try {
        const res = await api.get(`/api/staff/trek/${trek.id}/participants`);
        participants.value = res.data;
      } catch (err) {
        window.triggerToast("Failed to fetch participant list", "error");
      }
    };

    const openSlotsModal = (trek) => {
      selectedTrek.value = trek;
      slotsForm.available_slots = trek.available_slots;
    };

    const updateSlots = async () => {
      try {
        await api.put(`/api/staff/trek/${selectedTrek.value.id}`, {
          available_slots: slotsForm.available_slots
        });
        window.triggerToast("Available slots updated successfully", "success");
        const modalEl = document.getElementById('slotsModal');
        const modalInstance = bootstrap.Modal.getOrCreateInstance(modalEl);
        modalInstance.hide();
        fetchAssignedTreks().catch((refreshErr) => {
          console.error("Staff dashboard refresh failed after updating slots", refreshErr);
        });
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Failed to update slots", "error");
      }
    };

    const changeStatus = async (trekId, status) => {
      try {
        await api.put(`/api/staff/trek/${trekId}`, { status });
        window.triggerToast(`Trek status updated to ${status}`, "success");
        fetchAssignedTreks();
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Failed to change status", "error");
      }
    };

    let pollInterval = null;

    onMounted(() => {
      fetchAssignedTreks();
      pollInterval = setInterval(() => {
        fetchAssignedTreks();
      }, 10000);
    });

    onBeforeUnmount(() => {
      if (pollInterval) {
        clearInterval(pollInterval);
      }
    });

    return {
      assignedTreks,
      selectedTrek,
      participants,
      slotsForm,
      openParticipantsModal,
      openSlotsModal,
      updateSlots,
      changeStatus
    };
  }
};
</script>

<style scoped>
.bg-gradient {
  background: linear-gradient(135deg, #38bdf8, #818cf8);
}
</style>
