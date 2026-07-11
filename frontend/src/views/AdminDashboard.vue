<template>
  <div class="admin-dashboard-container">
    <div class="row mb-4">
      <div class="col">
        <h1 class="fw-bold text-gradient text-uppercase">Admin Management Console</h1>
        <p class="text-white-50">Manage staff members, trekking trails, system users, and track analytics.</p>
      </div>
    </div>

    <!-- Metrics Cards Row -->
    <div class="row g-3 mb-4">
      <div class="col-md-2 col-sm-4 col-6" v-for="(val, label) in metrics" :key="label">
        <div class="card bg-glass text-light border border-secondary shadow-sm text-center py-3 rounded-3">
          <h2 class="fw-bold text-info mb-1">{{ val }}</h2>
          <span class="fs-8 text-white-50 text-uppercase tracking-wider">{{ formatLabel(label) }}</span>
        </div>
      </div>
    </div>

    <!-- Navigation Tabs -->
    <ul class="nav nav-tabs border-secondary mb-4" id="adminTabs" role="tablist">
      <li class="nav-item">
        <button class="nav-link active text-light bg-transparent border-0 border-bottom-3" id="staff-tab" data-bs-toggle="tab" data-bs-target="#staff-pane" type="button" @click="activeTab = 'staff'">Staff Management</button>
      </li>
      <li class="nav-item">
        <button class="nav-link text-light bg-transparent border-0 border-bottom-3" id="treks-tab" data-bs-toggle="tab" data-bs-target="#treks-pane" type="button" @click="activeTab = 'treks'">Trek Trails</button>
      </li>
      <li class="nav-item">
        <button class="nav-link text-light bg-transparent border-0 border-bottom-3" id="users-tab" data-bs-toggle="tab" data-bs-target="#users-pane" type="button" @click="activeTab = 'users'">Users</button>
      </li>
      <li class="nav-item">
        <button class="nav-link text-light bg-transparent border-0 border-bottom-3" id="bookings-tab" data-bs-toggle="tab" data-bs-target="#bookings-pane" type="button" @click="activeTab = 'bookings'">Bookings Log</button>
      </li>
      <li class="nav-item">
        <button class="nav-link text-light bg-transparent border-0 border-bottom-3" id="reports-tab" data-bs-toggle="tab" data-bs-target="#reports-pane" type="button" @click="openReportsTab">Reports & Analytics</button>
      </li>
    </ul>

    <div class="tab-content" id="adminTabsContent">
      <div class="tab-pane fade show active" id="staff-pane" role="tabpanel">
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
          <h4 class="fw-bold text-light mb-0">Trek Staff Guides</h4>
          <div class="d-flex gap-2 align-items-center">
            <input type="text" v-model="staffSearchQuery" class="form-control bg-dark border-secondary text-light rounded-pill px-3 py-1 fs-7" placeholder="Search staff..." @input="fetchStaff" style="max-width: 200px;">
            <button class="btn btn-primary rounded-pill px-3 py-1 fs-7" data-bs-toggle="modal" data-bs-target="#staffModal" @click="resetStaffForm">
              + Add Staff
            </button>
          </div>
        </div>
        <div class="card bg-glass border-secondary rounded-3 p-3 overflow-auto">
          <table class="table table-dark table-hover table-borderless align-middle mb-0 text-white-50">
            <thead>
              <tr class="border-bottom border-secondary">
                <th>Name</th>
                <th>Email</th>
                <th>Experience</th>
                <th>Certifications</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in staffList" :key="s.id">
                <td class="text-light fw-bold">{{ s.name }}</td>
                <td>{{ s.email }}</td>
                <td>{{ s.experience }} Years</td>
                <td class="text-truncate" style="max-width: 200px;">{{ s.certifications || 'None' }}</td>
                <td>
                  <span :class="['badge rounded-pill', s.is_blacklisted ? 'bg-danger' : s.is_active ? 'bg-success' : 'bg-secondary']">
                    {{ s.is_blacklisted ? 'Blacklisted' : s.is_active ? 'Active' : 'Inactive' }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-2">
                    <button class="btn btn-outline-info btn-xs py-1 px-2 rounded-pill" data-bs-toggle="modal" data-bs-target="#staffModal" @click="editStaff(s)">Edit</button>
                    <button @click="toggleStaffBlacklist(s)" class="btn btn-outline-warning btn-xs py-1 px-2 rounded-pill">
                      {{ s.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
                    </button>
                    <button @click="toggleStaffActive(s)" class="btn btn-outline-secondary btn-xs py-1 px-2 rounded-pill">
                      {{ s.is_active ? 'Deactivate' : 'Activate' }}
                    </button>
                    <button @click="deleteStaff(s.id)" class="btn btn-outline-danger btn-xs py-1 px-2 rounded-pill">Delete</button>
                  </div>
                </td>
              </tr>
              <tr v-if="staffList.length === 0">
                <td colspan="6" class="text-center py-4 text-white-50">No staff members found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Treks Pane -->
      <div class="tab-pane fade" id="treks-pane" role="tabpanel">
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
          <h4 class="fw-bold text-light mb-0">Trekking Trails</h4>
          <div class="d-flex gap-2 align-items-center">
            <input type="text" v-model="trekSearchQuery" class="form-control bg-dark border-secondary text-light rounded-pill px-3 py-1 fs-7" placeholder="Search by location..." @input="fetchTreks" style="max-width: 200px;">
            <button class="btn btn-primary rounded-pill px-3 py-1 fs-7" data-bs-toggle="modal" data-bs-target="#trekModal" @click="resetTrekForm">
              + Create Trek
            </button>
          </div>
        </div>
        <div class="card bg-glass border-secondary rounded-3 p-3 overflow-auto">
          <table class="table table-dark table-hover table-borderless align-middle mb-0 text-white-50">
            <thead>
              <tr class="border-bottom border-secondary">
                <th>Trek Name</th>
                <th>Location</th>
                <th>Difficulty</th>
                <th>Slots</th>
                <th>Dates</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in treks" :key="t.id">
                <td class="text-light fw-bold">{{ t.trek_name }}</td>
                <td>{{ t.location }}</td>
                <td>
                  <span :class="['badge', t.difficulty === 'Easy' ? 'bg-success' : t.difficulty === 'Moderate' ? 'bg-warning' : 'bg-danger']">
                    {{ t.difficulty }}
                  </span>
                </td>
                <td>{{ t.available_slots }} / {{ t.total_slots }}</td>
                <td>{{ formatDate(t.start_date) }} to {{ formatDate(t.end_date) }}</td>
                <td>
                  <span :class="['badge rounded-pill', t.status === 'Open' ? 'bg-success' : t.status === 'Pending' ? 'bg-warning' : t.status === 'Completed' ? 'bg-info' : 'bg-secondary']">
                    {{ t.status }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-2">
                    <button class="btn btn-outline-info btn-xs py-1 px-2 rounded-pill" data-bs-toggle="modal" data-bs-target="#trekModal" @click="editTrek(t)">Edit</button>
                    <button @click="updateTrekStatus(t.id, 'Approved')" v-if="t.status === 'Pending'" class="btn btn-outline-success btn-xs py-1 px-2 rounded-pill">Approve</button>
                    <button @click="updateTrekStatus(t.id, 'Open')" v-if="t.status === 'Approved'" class="btn btn-outline-primary btn-xs py-1 px-2 rounded-pill">Open</button>
                    <button @click="updateTrekStatus(t.id, 'Closed')" v-if="t.status === 'Open'" class="btn btn-outline-warning btn-xs py-1 px-2 rounded-pill">Close</button>
                    <button @click="updateTrekStatus(t.id, 'Completed')" v-if="t.status === 'Open' || t.status === 'Closed'" class="btn btn-outline-info btn-xs py-1 px-2 rounded-pill">Complete</button>
                    <button @click="deleteTrek(t.id)" class="btn btn-outline-danger btn-xs py-1 px-2 rounded-pill">Delete</button>
                  </div>
                </td>
              </tr>
              <tr v-if="treks.length === 0">
                <td colspan="7" class="text-center py-4 text-white-50">No treks found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Users Pane -->
      <div class="tab-pane fade" id="users-pane" role="tabpanel">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h4 class="fw-bold text-light mb-0">Trekker Registry</h4>
          <div class="input-group search-bar">
            <input type="text" v-model="userSearchQuery" class="form-control bg-dark border-secondary text-light rounded-start-pill px-3" placeholder="Search by name/email/phone..." @input="fetchUsers">
            <button class="btn btn-secondary rounded-end-pill px-3" type="button">Search</button>
          </div>
        </div>
        <div class="card bg-glass border-secondary rounded-3 p-3 overflow-auto">
          <table class="table table-dark table-hover table-borderless align-middle mb-0 text-white-50">
            <thead>
              <tr class="border-bottom border-secondary">
                <th>Name</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Registration Date</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in usersList" :key="u.id">
                <td class="text-light fw-bold">{{ u.name }}</td>
                <td>{{ u.email }}</td>
                <td>{{ u.phone || 'N/A' }}</td>
                <td>{{ u.created_at }}</td>
                <td>
                  <span :class="['badge rounded-pill', u.is_blacklisted ? 'bg-danger' : u.is_active ? 'bg-success' : 'bg-secondary']">
                    {{ u.is_blacklisted ? 'Blacklisted' : u.is_active ? 'Active' : 'Inactive' }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-2">
                    <button @click="toggleUserBlacklist(u)" class="btn btn-outline-warning btn-xs py-1 px-2 rounded-pill">
                      {{ u.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
                    </button>
                    <button @click="toggleUserActive(u)" class="btn btn-outline-secondary btn-xs py-1 px-2 rounded-pill">
                      {{ u.is_active ? 'Deactivate' : 'Activate' }}
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="usersList.length === 0">
                <td colspan="6" class="text-center py-4 text-white-50">No trekkers found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Bookings Log Pane -->
      <div class="tab-pane fade" id="bookings-pane" role="tabpanel">
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
          <h4 class="fw-bold text-light mb-0">Bookings Log</h4>
          <div class="input-group search-bar" style="max-width: 300px;">
            <input type="text" v-model="bookingSearchQuery" class="form-control bg-dark border-secondary text-light rounded-start-pill px-3 fs-7" placeholder="Search user/trek..." @input="fetchBookings">
            <button class="btn btn-secondary rounded-end-pill px-3 fs-7" type="button" @click="fetchBookings">Search</button>
          </div>
        </div>
        <div class="card bg-glass border-secondary rounded-3 p-3 overflow-auto">
          <table class="table table-dark table-hover table-borderless align-middle mb-0 text-white-50 fs-7">
            <thead>
              <tr class="border-bottom border-secondary">
                <th>User Details</th>
                <th>Trek Details</th>
                <th>Remarks</th>
                <th>Booking Date</th>
                <th>Booking Status</th>
                <th>Payment</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookingsList" :key="b.id">
                <td>
                  <div class="text-light fw-bold">{{ b.user_name }}</div>
                  <div class="fs-8 text-white-50">{{ b.user_email }}</div>
                  <div class="fs-8 text-white-50" v-if="b.user_phone">{{ b.user_phone }}</div>
                </td>
                <td>
                  <div class="text-light fw-bold">{{ b.trek_name }}</div>
                  <div class="fs-8 text-white-50">{{ b.location }}</div>
                </td>
                <td class="text-truncate" style="max-width: 150px;">{{ b.remarks || '-' }}</td>
                <td>{{ b.booking_date }}</td>
                <td>
                  <span :class="['badge rounded-pill', b.booking_status === 'Booked' ? 'bg-success' : b.booking_status === 'Completed' ? 'bg-info' : 'bg-danger']">
                    {{ b.booking_status }}
                  </span>
                </td>
                <td>
                  <span :class="['badge rounded-pill', b.payment_status === 'Paid' ? 'bg-success' : b.payment_status === 'Pending' ? 'bg-warning' : b.payment_status === 'Failed' ? 'bg-danger' : 'bg-secondary']">
                    {{ b.payment_status }}
                  </span>
                </td>
              </tr>
              <tr v-if="bookingsList.length === 0">
                <td colspan="6" class="text-center py-4 text-white-50">No bookings found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Reports Pane -->
      <div class="tab-pane fade" id="reports-pane" role="tabpanel">
        <h4 class="fw-bold text-light mb-3">System Reports & Analytics</h4>
        
        <div class="row g-4 mb-4">
          <!-- Chart 1: Difficulty Breakdown -->
          <div class="col-md-4">
            <div class="card bg-glass border-secondary rounded-3 p-3 text-center shadow-sm">
              <h6 class="text-white-50 mb-3 text-uppercase">Trails by Difficulty</h6>
              <div class="chart-container">
                <canvas id="difficultyChart"></canvas>
              </div>
            </div>
          </div>
          <!-- Chart 2: Booking Status -->
          <div class="col-md-4">
            <div class="card bg-glass border-secondary rounded-3 p-3 text-center shadow-sm">
              <h6 class="text-white-50 mb-3 text-uppercase">Bookings by Status</h6>
              <div class="chart-container">
                <canvas id="bookingsChart"></canvas>
              </div>
            </div>
          </div>
          <!-- Chart 3: Monthly Distribution -->
          <div class="col-md-4">
            <div class="card bg-glass border-secondary rounded-3 p-3 text-center shadow-sm">
              <h6 class="text-white-50 mb-3 text-uppercase">Monthly Booking Volume</h6>
              <div class="chart-container">
                <canvas id="monthlyBookingsChart"></canvas>
              </div>
            </div>
          </div>
        </div>

        <div class="card bg-glass border-secondary rounded-3 p-3 text-center py-4">
          <h5 class="fw-bold text-light mb-2">Generate Monthly Summary Report</h5>
          <p class="text-white-50 fs-7">Creates an HTML report document outlining total treks, bookings, and popular metrics in your reports directory.</p>
          <div>
            <button @click="triggerMonthlyReport" class="btn btn-outline-info rounded-pill px-4">
              Trigger HTML Report Task
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Staff Creation / Update Modal -->
    <div class="modal fade" id="staffModal" tabindex="-1" aria-hidden="true" ref="staffModalRef">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content bg-dark border-secondary text-light">
          <div class="modal-header border-secondary">
            <h5 class="modal-title fw-bold text-gradient">{{ isEditingStaff ? 'Edit Staff Details' : 'Add New Trek Guide' }}</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="saveStaff">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Full Name</label>
                <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.name" required>
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Email Address</label>
                <input type="email" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.email" required :disabled="isEditingStaff">
              </div>
              <div class="mb-3" v-if="!isEditingStaff">
                <label class="form-label fs-7 text-white-50">Password</label>
                <input type="password" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.password" required>
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Phone</label>
                <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.phone">
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Years of Experience</label>
                <input type="number" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.experience">
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Certifications</label>
                <textarea class="form-control bg-dark border-secondary text-light rounded-3" rows="2" v-model="staffForm.certifications" placeholder="e.g. Mountaineering degrees..."></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Emergency Contact</label>
                <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="staffForm.emergency_contact">
              </div>
            </div>
            <div class="modal-footer border-secondary">
              <button type="button" class="btn btn-outline-secondary rounded-pill" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary rounded-pill px-4">Save</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Trek Creation / Update Modal -->
    <div class="modal fade" id="trekModal" tabindex="-1" aria-hidden="true" ref="trekModalRef">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content bg-dark border-secondary text-light">
          <div class="modal-header border-secondary">
            <h5 class="modal-title fw-bold text-gradient">{{ isEditingTrek ? 'Update Trek Trail' : 'Create Trek Trail' }}</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="saveTrek">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Trek Name</label>
                <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.trek_name" required>
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Location</label>
                <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.location" required>
              </div>
              <div class="mb-3">
                <label class="form-label fs-7 text-white-50">Description</label>
                <textarea class="form-control bg-dark border-secondary text-light rounded-3" rows="2" v-model="trekForm.description"></textarea>
              </div>
              <div class="row g-2 mb-3">
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">Difficulty</label>
                  <select class="form-select bg-dark border-secondary text-light rounded-pill" v-model="trekForm.difficulty" required>
                    <option value="Easy">Easy</option>
                    <option value="Moderate">Moderate</option>
                    <option value="Hard">Hard</option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">Duration (Days)</label>
                  <input type="number" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.duration_days" required>
                </div>
              </div>
              <div class="row g-2 mb-3">
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">Total Slots</label>
                  <input type="number" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.total_slots" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">Assign Guide (Staff)</label>
                  <select class="form-select bg-dark border-secondary text-light rounded-pill" v-model="trekForm.assigned_staff_id">
                    <option :value="null">-- Unassigned --</option>
                    <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }}</option>
                  </select>
                </div>
              </div>
              <div class="row g-2 mb-3">
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">Start Date</label>
                  <input type="date" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.start_date" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label fs-7 text-white-50">End Date</label>
                  <input type="date" class="form-control bg-dark border-secondary text-light rounded-pill" v-model="trekForm.end_date" required>
                </div>
              </div>
            </div>
            <div class="modal-footer border-secondary">
              <button type="button" class="btn btn-outline-secondary rounded-pill" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary rounded-pill px-4">Save</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, reactive } from 'vue';
import api from '../services/api';
import { Chart } from 'chart.js/auto';

export default {
  setup() {
    const activeTab = ref('staff');
    const metrics = ref({
      total_treks: 0,
      total_staff: 0,
      total_trekkers: 0,
      total_bookings: 0,
      active_treks: 0,
      completed_treks: 0
    });

    const staffList = ref([]);
    const treks = ref([]);
    const usersList = ref([]);
    const userSearchQuery = ref('');
    const staffSearchQuery = ref('');
    const trekSearchQuery = ref('');
    const bookingSearchQuery = ref('');
    const bookingsList = ref([]);

    // Modal Forms
    const isEditingStaff = ref(false);
    const staffForm = reactive({
      id: null,
      name: '',
      email: '',
      password: '',
      phone: '',
      experience: 0,
      certifications: '',
      emergency_contact: ''
    });

    const isEditingTrek = ref(false);
    const trekForm = reactive({
      id: null,
      trek_name: '',
      location: '',
      description: '',
      difficulty: 'Easy',
      duration_days: 1,
      total_slots: 10,
      assigned_staff_id: null,
      start_date: '',
      end_date: ''
    });

    // Chart instances
    let diffChart = null;
    let bksChart = null;
    let monthlyChart = null;

    const formatLabel = (str) => str.replace('_', ' ');

    const fetchStaff = async () => {
      try {
        const res = await api.get('/api/admin/staff', { params: { search: staffSearchQuery.value } });
        staffList.value = res.data;
      } catch (err) {
        console.error("Error fetching staff", err);
      }
    };

    const fetchTreks = async () => {
      try {
        const res = await api.get('/api/treks', { params: { status: '', location: trekSearchQuery.value } });
        treks.value = res.data;
      } catch (err) {
        console.error("Error fetching treks", err);
      }
    };

    const fetchBookings = async () => {
      try {
        const res = await api.get('/api/admin/bookings', { params: { search: bookingSearchQuery.value } });
        bookingsList.value = res.data;
      } catch (err) {
        console.error("Error fetching bookings", err);
      }
    };

    const fetchData = async () => {
      try {
        const statsRes = await api.get('/api/admin/dashboard');
        metrics.value = statsRes.data;

        await fetchStaff();
        await fetchTreks();
        await fetchBookings();
      } catch (err) {
        console.error("Error fetching admin data", err);
      }
    };

    const fetchUsers = async () => {
      try {
        const res = await api.get('/api/admin/users', { params: { search: userSearchQuery.value } });
        usersList.value = res.data;
      } catch (err) {
        console.error("Error fetching users", err);
      }
    };

    // Staff actions
    const resetStaffForm = () => {
      isEditingStaff.value = false;
      staffForm.id = null;
      staffForm.name = '';
      staffForm.email = '';
      staffForm.password = '';
      staffForm.phone = '';
      staffForm.experience = 0;
      staffForm.certifications = '';
      staffForm.emergency_contact = '';
    };

    const editStaff = (s) => {
      isEditingStaff.value = true;
      staffForm.id = s.id;
      staffForm.name = s.name;
      staffForm.email = s.email;
      staffForm.password = '';
      staffForm.phone = s.phone;
      staffForm.experience = s.experience;
      staffForm.certifications = s.certifications;
      staffForm.emergency_contact = s.emergency_contact;
    };

    const saveStaff = async () => {
      try {
        if (isEditingStaff.value) {
          await api.put(`/api/admin/staff/${staffForm.id}`, staffForm);
          window.triggerToast("Staff updated successfully", "success");
        } else {
          await api.post('/api/admin/staff', staffForm);
          window.triggerToast("Staff added successfully", "success");
        }
        // Hide modal
        const modalEl = document.getElementById('staffModal');
        const modalInstance = bootstrap.Modal.getOrCreateInstance(modalEl);
        modalInstance.hide();
        fetchData().catch((refreshErr) => {
          console.error("Admin dashboard refresh failed after saving staff", refreshErr);
        });
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Failed to save staff", "error");
      }
    };

    const toggleStaffBlacklist = async (s) => {
      try {
        await api.put(`/api/admin/staff/${s.id}/status`, { is_blacklisted: !s.is_blacklisted });
        window.triggerToast("Staff blacklist status updated", "success");
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to update status", "error");
      }
    };

    const toggleStaffActive = async (s) => {
      try {
        await api.put(`/api/admin/staff/${s.id}/status`, { is_active: !s.is_active });
        window.triggerToast("Staff activation status updated", "success");
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to update status", "error");
      }
    };

    const deleteStaff = async (id) => {
      if (!confirm("Are you sure you want to delete this staff member?")) return;
      try {
        await api.delete(`/api/admin/staff/${id}`);
        window.triggerToast("Staff deleted", "success");
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to delete staff", "error");
      }
    };

    // User actions
    const toggleUserBlacklist = async (u) => {
      try {
        await api.put(`/api/admin/user/${u.id}/status`, { is_blacklisted: !u.is_blacklisted });
        window.triggerToast("User blacklist status updated", "success");
        fetchUsers();
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to update status", "error");
      }
    };

    const toggleUserActive = async (u) => {
      try {
        await api.put(`/api/admin/user/${u.id}/status`, { is_active: !u.is_active });
        window.triggerToast("User activation status updated", "success");
        fetchUsers();
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to update status", "error");
      }
    };

    // Trek actions
    const resetTrekForm = () => {
      isEditingTrek.value = false;
      trekForm.id = null;
      trekForm.trek_name = '';
      trekForm.location = '';
      trekForm.description = '';
      trekForm.difficulty = 'Easy';
      trekForm.duration_days = 1;
      trekForm.total_slots = 10;
      trekForm.assigned_staff_id = null;
      trekForm.start_date = '';
      trekForm.end_date = '';
    };

    const editTrek = (t) => {
      isEditingTrek.value = true;
      trekForm.id = t.id;
      trekForm.trek_name = t.trek_name;
      trekForm.location = t.location;
      trekForm.description = t.description;
      trekForm.difficulty = t.difficulty;
      trekForm.duration_days = t.duration_days;
      trekForm.total_slots = t.total_slots;
      trekForm.assigned_staff_id = t.assigned_staff_id;
      trekForm.start_date = t.start_date;
      trekForm.end_date = t.end_date;
    };

    const saveTrek = async () => {
      try {
        if (isEditingTrek.value) {
          await api.put(`/api/admin/trek/${trekForm.id}`, trekForm);
          window.triggerToast("Trek updated successfully", "success");
        } else {
          await api.post('/api/admin/trek', trekForm);
          window.triggerToast("Trek created successfully", "success");
        }
        const modalEl = document.getElementById('trekModal');
        const modalInstance = bootstrap.Modal.getOrCreateInstance(modalEl);
        modalInstance.hide();
        fetchData().catch((refreshErr) => {
          console.error("Admin dashboard refresh failed after saving trek", refreshErr);
        });
      } catch (err) {
        window.triggerToast(err.response?.data?.error || "Failed to save trek", "error");
      }
    };

    const updateTrekStatus = async (id, status) => {
      try {
        await api.put(`/api/admin/trek/${id}`, { status });
        window.triggerToast(`Trek marked as ${status}`, "success");
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to update status", "error");
      }
    };

    const deleteTrek = async (id) => {
      if (!confirm("Are you sure you want to delete this trek trail?")) return;
      try {
        await api.delete(`/api/admin/trek/${id}`);
        window.triggerToast("Trek deleted", "success");
        fetchData();
      } catch (err) {
        window.triggerToast("Failed to delete trek", "error");
      }
    };

    // Reports Chart Loading
    const openReportsTab = () => {
      activeTab.value = 'reports';
      setTimeout(() => {
        renderCharts();
      }, 200);
    };

    const renderCharts = async () => {
      try {
        const res = await api.get('/api/admin/reports/statistics');
        const data = res.data;

        // Invalidate older charts if existing
        if (diffChart) diffChart.destroy();
        if (bksChart) bksChart.destroy();
        if (monthlyChart) monthlyChart.destroy();

        // 1. Difficulty Chart
        const diffCtx = document.getElementById('difficultyChart').getContext('2d');
        const diffLabels = Object.keys(data.difficulty);
        const diffValues = Object.values(data.difficulty);
        diffChart = new Chart(diffCtx, {
          type: 'doughnut',
          data: {
            labels: diffLabels,
            datasets: [{
              data: diffValues,
              backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
              borderWidth: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#fff' } } }
          }
        });

        // 2. Booking Status Chart
        const bksCtx = document.getElementById('bookingsChart').getContext('2d');
        const bksLabels = Object.keys(data.bookings);
        const bksValues = Object.values(data.bookings);
        bksChart = new Chart(bksCtx, {
          type: 'pie',
          data: {
            labels: bksLabels,
            datasets: [{
              data: bksValues,
              backgroundColor: ['#6366f1', '#f43f5e', '#06b6d4'],
              borderWidth: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#fff' } } }
          }
        });

        // 3. Monthly Bookings Bar Chart
        const monthlyCtx = document.getElementById('monthlyBookingsChart').getContext('2d');
        const monthlyLabels = Object.keys(data.monthly_bookings).sort();
        const monthlyValues = monthlyLabels.map(k => data.monthly_bookings[k]);
        monthlyChart = new Chart(monthlyCtx, {
          type: 'bar',
          data: {
            labels: monthlyLabels,
            datasets: [{
              label: 'Bookings Volume',
              data: monthlyValues,
              backgroundColor: '#3b82f6'
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
              x: { ticks: { color: '#fff' }, grid: { color: '#334155' } },
              y: { ticks: { color: '#fff', stepSize: 1 }, grid: { color: '#334155' } }
            },
            plugins: { legend: { labels: { color: '#fff' } } }
          }
        });

      } catch (err) {
        console.error("Error loading charts", err);
      }
    };

    const triggerMonthlyReport = async () => {
      try {
        const res = await api.post('/api/admin/reports/trigger');
        const filename = res.data.filename;

        // Download the generated file
        const dlRes = await api.get(`/api/admin/reports/download/${filename}`, { responseType: 'blob' });
        const url = URL.createObjectURL(new Blob([dlRes.data], { type: 'text/html' }));
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);

        window.triggerToast("Report generated and downloaded!", "success");
      } catch (err) {
        const msg = err.response?.data?.error || "Failed to generate report";
        window.triggerToast(msg, "error");
      }
    };

    const formatDate = (str) => {
      if (!str) return '';
      return str.split('T')[0];
    };

    onMounted(() => {
      fetchData();
      fetchUsers();
    });

    return {
      activeTab,
      metrics,
      staffList,
      treks,
      usersList,
      userSearchQuery,
      staffSearchQuery,
      trekSearchQuery,
      bookingSearchQuery,
      bookingsList,
      fetchStaff,
      fetchTreks,
      fetchBookings,
      staffForm,
      isEditingStaff,
      trekForm,
      isEditingTrek,
      formatLabel,
      fetchUsers,
      resetStaffForm,
      editStaff,
      saveStaff,
      toggleStaffBlacklist,
      toggleStaffActive,
      deleteStaff,
      toggleUserBlacklist,
      toggleUserActive,
      resetTrekForm,
      editTrek,
      saveTrek,
      updateTrekStatus,
      deleteTrek,
      openReportsTab,
      triggerMonthlyReport,
      formatDate
    };
  }
};
</script>

<style scoped>
.search-bar {
  max-width: 300px;
}
.chart-container {
  position: relative;
  height: 220px;
  width: 100%;
}

.admin-dashboard-container{
  background-color: rgb(28, 24, 52);
  min-height: 100vh;
}
</style>
