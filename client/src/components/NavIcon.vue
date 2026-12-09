<template>
  <svg
    class="nav-icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.75"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path v-for="d in paths" :key="d" :d="d" />
  </svg>
</template>

<script>
import { computed } from 'vue'

// Stroke icons drawn on a 24x24 grid (Lucide-style, no dependency)
const ICONS = {
  dashboard: [
    'M3 3h7v9H3z',
    'M14 3h7v5h-7z',
    'M14 12h7v9h-7z',
    'M3 16h7v5H3z'
  ],
  package: [
    'M21 8l-9-5-9 5v8l9 5 9-5z',
    'M3 8l9 5 9-5',
    'M12 13v8',
    'M7.5 5.5l9 5'
  ],
  'clipboard-list': [
    'M9 4h6a1 1 0 0 1 1 1v1a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z',
    'M16 5h2a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2',
    'M9 12h6',
    'M9 16h6'
  ],
  wallet: [
    'M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-3',
    'M3 7h16a2 2 0 0 1 2 2v3h-5a2 2 0 0 0 0 4h5',
    'M16 14h.01'
  ],
  'trending-up': [
    'M3 17l6-6 4 4 8-8',
    'M15 7h6v6'
  ],
  'bar-chart': [
    'M3 3v18h18',
    'M8 17v-5',
    'M13 17V8',
    'M18 17v-8'
  ],
  'alert-triangle': [
    'M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z',
    'M12 9v4',
    'M12 17h.01'
  ],
  'chevron-left': ['M15 18l-6-6 6-6'],
  'chevron-right': ['M9 18l6-6-6-6'],
  menu: ['M4 6h16', 'M4 12h16', 'M4 18h16'],
  x: ['M18 6L6 18', 'M6 6l12 12'],
  check: ['M20 6L9 17l-5-5'],
  logo: [
    'M12 2l8.66 5v10L12 22l-8.66-5V7z',
    'M12 22V12',
    'M20.66 7L12 12 3.34 7'
  ]
}

export default {
  name: 'NavIcon',
  props: {
    name: {
      type: String,
      required: true
    },
    size: {
      type: [Number, String],
      default: 20
    }
  },
  setup(props) {
    const paths = computed(() => ICONS[props.name] || [])
    return { paths }
  }
}
</script>

<style scoped>
.nav-icon {
  flex-shrink: 0;
  display: block;
}
</style>
