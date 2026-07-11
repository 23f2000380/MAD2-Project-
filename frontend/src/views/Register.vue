<template>
  <div class="row justify-content-center align-items-center min-vh-75">
    <div class="col-md-5">
      <div class="card bg-glass text-light border border-secondary shadow-lg p-4 rounded-4">
        <div class="card-body">
          <h2 class="text-center mb-4 fw-bold text-gradient text-uppercase">Trekker Sign Up</h2>
          
          <div v-if="error" class="alert alert-danger bg-danger-subtle text-danger border-danger fs-7 py-2" role="alert">
            {{ error }}
          </div>

          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label for="name" class="form-label fs-7 text-white-50">Full Name</label>
              <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill px-3" id="name" v-model="name" required placeholder="John Doe">
            </div>

            <div class="mb-3">
              <label for="email" class="form-label fs-7 text-white-50">Email Address</label>
              <input type="email" class="form-control bg-dark border-secondary text-light rounded-pill px-3" id="email" v-model="email" required placeholder="name@example.com">
            </div>

            <div class="mb-3">
              <label for="phone" class="form-label fs-7 text-white-50">Phone Number</label>
              <input type="text" class="form-control bg-dark border-secondary text-light rounded-pill px-3" id="phone" v-model="phone" placeholder="9876543210">
            </div>
            
            <div class="mb-4">
              <label for="password" class="form-label fs-7 text-white-50">Password</label>
              <input type="password" class="form-control bg-dark border-secondary text-light rounded-pill px-3" id="password" v-model="password" required placeholder="Min 6 characters">
            </div>

            <button type="submit" :disabled="loading" class="btn btn-primary btn-lg w-100 rounded-pill fs-6 shadow-sm mb-3">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
              Register
            </button>
          </form>

          <div class="text-center mt-3 fs-7 text-white-50">
            Already have an account? 
            <router-link to="/login" class="text-info text-decoration-none fw-semibold">Sign In</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../services/api';

export default {
  setup() {
    const router = useRouter();
    const name = ref('');
    const email = ref('');
    const phone = ref('');
    const password = ref('');
    const loading = ref(false);
    const error = ref('');

    const handleRegister = async () => {
      loading.value = true;
      error.value = '';
      try {
        await api.post('/api/auth/register', {
          name: name.value,
          email: email.value,
          phone: phone.value,
          password: password.value
        });
        
        window.triggerToast("Registration successful! Please login.", "success");
        router.push({ name: 'Login' });
      } catch (err) {
        error.value = err.response?.data?.error || 'Registration failed. Try again.';
        window.triggerToast(error.value, "error");
      } finally {
        loading.value = false;
      }
    };

    return {
      name,
      email,
      phone,
      password,
      loading,
      error,
      handleRegister
    };
  }
};
</script>

<style scoped>
.min-vh-75 {
  min-height: 75vh;
}


</style>
