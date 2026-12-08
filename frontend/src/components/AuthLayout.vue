<script setup>
import SkillMatch from './SkillMatch.vue'

defineProps({ title: { type: String, required: true }, lead: { type: String, default: '' } })
</script>

<template>
  <div class="auth">
    <aside class="art" aria-hidden="true">
      <div class="brand">Skillmatch</div>
      <div>
        <p class="big">See which of your skills each job asks for, before you apply.</p>
        <div class="sample">
          <p class="eyebrow">Frontend developer · Acme · Pune</p>
          <SkillMatch required="Vue, TypeScript, CSS, Testing, Figma" have="vue, css, typescript" />
        </div>
      </div>
    </aside>
    <main class="form-side">
      <div class="card">
        <h1 class="page-title">{{ title }}</h1>
        <p v-if="lead" class="page-lead">{{ lead }}</p>
        <slot />
      </div>
    </main>
  </div>
</template>

<style scoped>
.auth { min-height: 100vh; display: grid; grid-template-columns: 5fr 6fr; }
.art { background: var(--indigo); color: #fff; padding: 32px clamp(24px, 4vw, 56px); display: flex; flex-direction: column; justify-content: space-between; gap: 32px; }
.brand { font-family: var(--display); font-weight: 700; font-size: 20px; letter-spacing: -.03em; }
.big { font-family: var(--display); font-weight: 700; font-size: clamp(28px, 3.4vw, 42px); line-height: 1.12; letter-spacing: -.03em; margin: 0 0 28px; max-width: 16ch; }
.sample { background: #fff; color: var(--ink); border-radius: 14px; padding: 18px; max-width: 380px; }
.form-side { display: grid; place-items: center; padding: 40px 16px; }
.card { width: 100%; max-width: 440px; }
.card :deep(form) { margin-top: 24px; }
@media (max-width: 820px) {
  .auth { grid-template-columns: 1fr; }
  .art { padding: 18px 16px; }
  .art > div:last-child { display: none; }
  .form-side { place-items: start center; padding-top: 28px; }
}
</style>
