<script setup>
import { computed } from 'vue'
import { matchSkills } from '@/session'

// The skills a job asks for, with the ones this person has filled in mint.
const props = defineProps({
  required: { type: String, default: '' },
  have: { type: String, default: '' },
  who: { type: String, default: 'you' },
})
const m = computed(() => matchSkills(props.required, props.have))
const share = computed(() => (m.value.need.length ? m.value.hits.length / m.value.need.length : 0))
</script>

<template>
  <div v-if="m.need.length" class="match">
    <div class="meter-row">
      <span class="meter" role="img" :aria-label="`${who === 'you' ? 'You have' : `${who} has`} ${m.hits.length} of ${m.need.length} required skills`">
        <i v-for="(s, k) in m.need" :key="k" :class="{ on: k < m.hits.length }" />
      </span>
      <span class="count"><strong>{{ m.hits.length }}/{{ m.need.length }}</strong> skills {{ who === 'you' ? 'you have' : 'matched' }}</span>
    </div>
    <ul class="chips">
      <li v-for="s in m.need" :key="s" :class="{ hit: m.hits.includes(s) }">
        <span v-if="m.hits.includes(s)" aria-hidden="true">✓</span>{{ s }}<span v-if="m.hits.includes(s)" class="sr-only"> (matched)</span>
      </li>
    </ul>
  </div>
  <p v-else class="none">No skills listed for this job.</p>
  <span v-if="share === 1 && m.need.length" class="sr-only">Full match</span>
</template>

<style scoped>
.meter-row { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.meter { display: inline-flex; gap: 3px; }
.meter i { width: 14px; height: 6px; border-radius: 3px; background: var(--line); }
.meter i.on { background: var(--match); }
.count { font-size: 13px; color: var(--muted); }
.count strong { color: var(--ink); }
.chips { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
.chips li { font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--surface-2); color: var(--muted); display: inline-flex; gap: 4px; }
.chips li.hit { background: var(--match-soft); color: var(--match); }
.none { margin: 0; font-size: 13px; color: var(--faint); }
</style>
