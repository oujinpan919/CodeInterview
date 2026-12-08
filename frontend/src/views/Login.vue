<template>
  <section class="auth-page">
    <div class="auth-card">
      <h1 class="auth-card__title">登录码上记</h1>
      <p class="auth-card__subtitle">面试题库 · 三档自评 · 错题复习</p>

      <p v-if="registered" class="auth-card__notice" role="status">注册成功，请登录</p>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        @submit.prevent="handleSubmit"
      >
        <el-form-item label="昵称" prop="nickname">
          <el-input
            ref="nicknameInputRef"
            v-model="form.nickname"
            placeholder="请输入昵称"
            maxlength="20"
            autocomplete="username"
            @keyup.enter="handleSubmit"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            placeholder="请输入密码"
            maxlength="32"
            autocomplete="current-password"
            @keyup.enter="handleSubmit"
          />
        </el-form-item>

        <p class="auth-card__error" role="alert">{{ formError }}</p>

        <el-button
          class="auth-card__submit"
          type="primary"
          native-type="submit"
          :loading="submitting"
          :disabled="lockSeconds > 0"
        >
          {{ submitText }}
        </el-button>
      </el-form>

      <!-- 演示入口：一键用内置 admin 账号登录。
           无条件显示的前提是「本站不对外网部署」——见 handleDemoLogin 的注释。 -->
      <div class="auth-card__divider" aria-hidden="true">
        <span class="auth-card__divider-line"></span>
        <span class="auth-card__divider-text">或</span>
        <span class="auth-card__divider-line"></span>
      </div>

      <el-button
        class="auth-card__demo"
        :loading="demoSubmitting"
        :disabled="submitting || lockSeconds > 0"
        @click="handleDemoLogin"
      >
        演示账号登录
      </el-button>
      <p class="auth-card__demo-tip">使用内置 admin 账号直接进入，无需输入密码。</p>

      <p class="auth-card__footer">
        还没有账号？
        <RouterLink to="/register" class="auth-card__link">去注册</RouterLink>
      </p>
      <p class="auth-card__tip">会话仅在当前标签页有效，关闭标签页后需重新登录。</p>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

/** 演示账号（db/seed-demo.sql 固定写入的 admin，role=1）。见 handleDemoLogin 的说明。 */
const DEMO_NICKNAME = 'admin'
const DEMO_PASSWORD = '123456'

const formRef = ref(null)
const nicknameInputRef = ref(null)

const form = reactive({
  nickname: '',
  password: ''
})

const rules = {
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { max: 20, message: '昵称不能超过 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { max: 32, message: '密码不能超过 32 位', trigger: 'blur' }
  ]
}

const submitting = ref(false)
const demoSubmitting = ref(false)
const formError = ref('')
const lockSeconds = ref(0)
let lockTimer = null

const registered = computed(() => route.query.registered === '1')

const submitText = computed(() =>
  lockSeconds.value > 0 ? `${lockSeconds.value} 秒后可重试` : '登录'
)

// 只接受站内路径，避免 redirect 被用作开放跳转
const redirectTarget = computed(() => {
  const redirect = route.query.redirect
  return typeof redirect === 'string' && /^\/(?!\/)/.test(redirect) ? redirect : '/home'
})

onMounted(() => {
  if (nicknameInputRef.value) nicknameInputRef.value.focus()
})

onUnmounted(() => {
  if (lockTimer) clearInterval(lockTimer)
})

function startLock() {
  lockSeconds.value = 60
  if (lockTimer) clearInterval(lockTimer)
  lockTimer = setInterval(() => {
    lockSeconds.value -= 1
    if (lockSeconds.value <= 0) {
      clearInterval(lockTimer)
      lockTimer = null
      lockSeconds.value = 0
    }
  }, 1000)
}

function messageOf(error) {
  const code = error && error.code
  if (code === 40101) return '昵称或密码错误'
  if (code === 40102) return '账号已被禁用，请联系管理员'
  if (code === 42903) {
    startLock()
    return '尝试次数过多，请 10 分钟后再试'
  }
  if (code === 40300) return '没有权限执行该操作'
  return (error && error.message) || '登录失败，请稍后重试'
}

async function handleSubmit() {
  if (submitting.value || lockSeconds.value > 0) return
  if (!formRef.value) return
  formError.value = ''
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await userStore.login(form.nickname.trim(), form.password)
    router.replace(redirectTarget.value)
  } catch (error) {
    formError.value = messageOf(error)
  } finally {
    submitting.value = false
  }
}

/**
 * 演示账号一键登录（内置 admin / 123456）。
 *
 * 为什么是无条件显示、不挂环境开关：
 * 本站按「不对外网部署」使用（本机 / 内网演示），admin 与 demo 账号始终由
 * db/seed-demo.sql 保证存在。若将来要公网部署，必须先删掉这段入口——因为
 * ProductionAdminGuard 会在 prod profile 下拒绝「密码仍是 123456 的管理员」启动，
 * 届时这个按钮必然登录失败，且口令会明文暴露在 SPA 产物里。
 *
 * 与普通登录的两点差异：
 * 1. 不校验表单：演示凭证是常量，走 formRef.validate() 只会把用户没填的字段
 *    标红，反而误导；这里先把凭证写回表单，失败时用户能直接看到用了什么账号。
 * 2. 失败文案独立：admin 密码若被改过，报「昵称或密码错误」会让用户以为是自己
 *    输错了。同时**不调用 startLock()**——演示按钮与普通登录共用
 *    LoginAttemptGuard 的 IP+昵称计数，若在这里反复失败会把 admin 昵称锁死
 *    10 分钟，连站长自己也登不进来。
 */
async function handleDemoLogin() {
  if (demoSubmitting.value || submitting.value || lockSeconds.value > 0) return
  formError.value = ''
  form.nickname = DEMO_NICKNAME
  form.password = DEMO_PASSWORD
  // 程序化赋值不会触发 blur 校验，之前残留的「请输入昵称」会一直挂着；
  // 这里显式清掉，避免失败时行内错误与卡片错误同时出现。
  if (formRef.value) formRef.value.clearValidate()
  demoSubmitting.value = true
  try {
    await userStore.login(DEMO_NICKNAME, DEMO_PASSWORD)
    router.replace(redirectTarget.value)
  } catch (error) {
    const code = error && error.code
    if (code === 40101) {
      formError.value = '演示账号不可用（密码可能已被修改），请手动登录'
    } else if (code === 40102) {
      formError.value = '演示账号已被禁用，请联系管理员'
    } else if (code === 42903) {
      // 不启动 60 秒倒计时：避免演示入口把 admin 昵称反复推入锁定
      formError.value = '登录尝试过于频繁，请稍后再试'
    } else {
      formError.value = (error && error.message) || '演示登录失败，请稍后重试'
    }
  } finally {
    demoSubmitting.value = false
  }
}
</script>

<style scoped>
.auth-page {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
}

.auth-card {
  width: 100%;
  max-width: 400px;
  padding: var(--space-8);
  background-color: var(--color-bg-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card);
  box-shadow: 0 12px 32px rgba(var(--color-text-rgb), 0.08);
}

.auth-card__title {
  font-size: var(--font-size-h2);
  line-height: var(--line-height-h2);
  text-align: center;
}

.auth-card__subtitle {
  margin: var(--space-2) 0 var(--space-6);
  color: var(--color-text-secondary);
  font-size: var(--font-size-aux);
  line-height: var(--line-height-aux);
  text-align: center;
}

.auth-card__notice {
  margin-bottom: var(--space-4);
  padding: var(--space-2) var(--space-3);
  color: var(--color-success);
  font-size: var(--font-size-aux);
  line-height: var(--line-height-aux);
  background-color: rgba(var(--color-success-rgb), 0.08);
  border-radius: var(--radius-tag);
}

.auth-card__error {
  min-height: 22px;
  margin: 0 0 var(--space-3);
  color: var(--color-danger);
  font-size: var(--font-size-body);
  line-height: var(--line-height-body);
}

.auth-card__submit {
  width: 100%;
  min-height: 44px;
  border-radius: var(--radius-button);
}

.auth-card__divider {
  display: flex;
  gap: var(--space-3);
  align-items: center;
  margin: var(--space-4) 0 var(--space-3);
}

.auth-card__divider-line {
  flex: 1;
  height: 1px;
  background-color: var(--color-border);
}

.auth-card__divider-text {
  flex-shrink: 0;
  color: var(--color-text-secondary);
  font-size: var(--font-size-aux);
  line-height: var(--line-height-aux);
}

.auth-card__demo {
  width: 100%;
  min-height: 44px;
  border-radius: var(--radius-button);
}

.auth-card__demo-tip {
  margin: var(--space-2) 0 0;
  color: var(--color-text-secondary);
  font-size: var(--font-size-aux);
  line-height: var(--line-height-aux);
  text-align: center;
}

.auth-card__footer {
  margin-top: var(--space-5);
  color: var(--color-text-secondary);
  font-size: var(--font-size-body);
  line-height: var(--line-height-body);
  text-align: center;
}

.auth-card__link {
  color: var(--color-primary);
}

.auth-card__link:hover {
  color: var(--color-primary-hover);
  text-decoration: underline;
}

.auth-card__tip {
  margin-top: var(--space-4);
  color: var(--color-text-secondary);
  font-size: var(--font-size-aux);
  line-height: var(--line-height-aux);
  text-align: center;
}

.auth-card :deep(.el-input__wrapper) {
  min-height: 44px;
}

@media (max-width: 767px) {
  .auth-card {
    max-width: none;
    padding: var(--space-5) var(--space-4);
    border: 0;
    border-radius: var(--radius-card);
    box-shadow: none;
  }
}
</style>
