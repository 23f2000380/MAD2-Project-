<template>
  <div class="app-container">
    <!-- Navbar (Only when user is authenticated) -->
    <AppNavbar
      :user="user"
      :is-authenticated="isAuthenticated"
      :notification-count="notificationCount"
      :notifications="state.notifications"
      @logout="handleLogout"
      @load-notifications="loadNotifications"
      @mark-read="markRead"
    />

    <!-- Main View Content -->
    <main class="tma-main">
      <router-view></router-view>
    </main>

    <!-- Global Toast Container -->
    <ToastContainer :toasts="toasts" @remove="removeToast" />
  </div>
</template>

<script>
import { computed, ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import store from './store';
import AppNavbar from './components/common/Navbar.vue';
import ToastContainer from './components/common/ToastContainer.vue';

export default {
  components: {
    AppNavbar,
    ToastContainer
  },
  setup() {
    const router = useRouter();
    const user = computed(() => store.state.user);
    const isAuthenticated = store.isAuthenticated;
    const notificationCount = store.notificationCount;
    const state = store.state;
    const toasts = ref([]);

    const loadNotifications = () => {
      store.fetchNotifications();
    };

    const markRead = (id) => {
      store.markNotificationRead(id);
    };

    const handleLogout = () => {
      store.logout();
      router.push({ name: 'Login' });
    };

    const triggerToast = (message, type = 'success') => {
      const id = Date.now();
      toasts.value.push({ id, message, type });
      setTimeout(() => {
        removeToast(id);
      }, 5000);
    };

    const removeToast = (id) => {
      toasts.value = toasts.value.filter(t => t.id !== id);
    };

    onMounted(() => {
      window.triggerToast = triggerToast;
      // Start background polling for notifications for trekkers
      setInterval(() => {
        if (isAuthenticated.value && store.state.user?.role === 'TREKKER') {
          store.fetchNotifications();
        }
      }, 15000);
    });

    return {
      user,
      isAuthenticated,
      notificationCount,
      state,
      loadNotifications,
      markRead,
      handleLogout,
      toasts,
      removeToast
    };
  }
};
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background-color: #13100e;
  color: #e2e8f0;
}
</style>
