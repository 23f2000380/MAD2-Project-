<template>
  <div class="login-page">
    <div class="login-card glass-card">
      <div class="login-logo">
        <div class="logo-icon">🏔</div>
        <h1 class="login-title">Trekker Hub</h1>
        <p class="login-sub">Mountain Adventure Management</p>
      </div>

      <div v-if="error" class="tma-alert tma-alert-danger">
        ⚠ {{ error }}
      </div>

      <!-- Quick login selector -->
      <div class="role-selector">
        <p class="role-selector-label">Sign in as</p>
        <div class="role-options">
          <button
            v-for="r in roles"
            :key="r.key"
            type="button"
            class="role-option"
            :class="{ active: selectedRole === r.key }"
            @click="selectRole(r)"
          >
            <span class="role-option-icon">{{ r.icon }}</span>
            <span class="role-option-name">{{ r.label }}</span>
          </button>
        </div>
      </div>

      <form @submit.prevent="handleLogin">
        <div class="tma-form-group">
          <label class="tma-label" for="email">Email</label>
          <input
            type="email"
            id="email"
            class="tma-input"
            v-model="email"
            required
            placeholder="you@example.com"
            autocomplete="email"
          >
        </div>

        <div class="tma-form-group">
          <label class="tma-label" for="password">Password</label>
          <input
            type="password"
            id="password"
            class="tma-input"
            v-model="password"
            required
            placeholder="••••••••"
            autocomplete="current-password"
          >
        </div>

        <button type="submit" :disabled="loading" class="btn-tma btn-primary-tma login-btn">
          <span v-if="loading" class="spinner-tma"></span>
          <span>{{ loading ? 'Signing in...' : 'Sign In' }}</span>
        </button>
      </form>

      <p class="login-register-link">
        New here? <router-link to="/register">Create a trekker account</router-link>
      </p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../services/api';
import store from '../store';

export default {
  setup() {
    const router = useRouter();
    const email = ref('');
    const password = ref('');
    const loading = ref(false);
    const error = ref('');
    const selectedRole = ref('');

    const roles = [
      { key: 'admin',   label: 'Admin',   icon: '🛡'  },
      { key: 'staff',   label: 'Staff',   icon: '🧑‍💼' },
      { key: 'trekker', label: 'Trekker', icon: '🥾'  },
    ];

    const selectRole = (r) => {
      selectedRole.value = r.key;
    };

    const handleLogin = async () => {
      loading.value = true;
      error.value = '';
      try {
        const res = await api.post('/api/auth/login', {
          email: email.value,
          password: password.value
        });

        const { user, access_token, refresh_token } = res.data;

        // Role restriction if a role was selected as Staff , Admin and Trekker..
        if (selectedRole.value && user.role.toLowerCase() !== selectedRole.value) {
          error.value = `These credentials don't belong to a ${selectedRole.value} account.`;
          window.triggerToast(error.value, "error");
          loading.value = false;
          return;
        }

        store.login(user, access_token, refresh_token);

        window.triggerToast("Welcome back, " + user.name + "!", "success");

        if (user.role === 'ADMIN') {
          router.push({ name: 'AdminDashboard' });
        } else if (user.role === 'STAFF') {
          router.push({ name: 'StaffDashboard' });
        } else {
          router.push({ name: 'TrekkerDashboard' });
        }
      } catch (err) {
        error.value = err.response?.data?.error || 'Failed to authenticate. Please check connection.';
        window.triggerToast(error.value, "error");
      } finally {
        loading.value = false;
      }
    };

    return { email, password, loading, error, selectedRole, roles, selectRole, handleLogin };
  }
};
</script>

<style scoped>
.login-page {
  min-height: calc(100vh - 64px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px 16px;
}

.login-card {
  width: 100%;
  max-width: 440px;
}

.login-logo {
  text-align: center;
  margin-bottom: 28px;
}
.logo-icon { font-size: 2.4rem; margin-bottom: 8px; }
.login-title {
  font-family: 'Poppins', sans-serif;
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px;
}
.login-sub {
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Role selector */
.role-selector {
  margin-bottom: 24px;
}
.role-selector-label {
  font-size: 0.78rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.6px;
  color: var(--text-muted);
  margin: 0 0 10px;
}
.role-options {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.role-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 12px 8px;
  background: var(--dark-bg);
  border: 1px solid var(--dark-border);
  border-radius: 10px;
  cursor: pointer;
  transition: var(--transition);
  color: var(--text-secondary);
}
.role-option:hover {
  border-color: var(--primary);
  color: var(--text-primary);
  background: var(--dark-card2);
}
.role-option.active {
  border-color: var(--primary);
  background: rgba(200, 121, 65, 0.12);
  color: var(--accent);
}
.role-option-icon { font-size: 1.3rem; line-height: 1; }
.role-option-name { font-size: 0.78rem; font-weight: 600; }

.login-btn {
  width: 100%;
  margin-top: 8px;
  justify-content: center;
  gap: 10px;
}

.login-register-link {
  text-align: center;
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-top: 20px;
}
.login-register-link a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 500;
}
.login-register-link a:hover { text-decoration: underline; }
</style>
