import { ref, computed, watch } from 'vue'

// Shared shell state (singleton pattern, like useFilters)
//
// Breakpoints:
//   >= 1024px  desktop: full sidebar or icon rail, user's choice (persisted)
//   768-1023px tablet:  icon rail by default; expanding overlays the content
//   <  768px   mobile:  sidebar hidden, opened as an off-canvas drawer
const STORAGE_KEY = 'app-sidebar-collapsed'
const NARROW_QUERY = '(max-width: 1023px)'
const MOBILE_QUERY = '(max-width: 767px)'

const narrowMql = window.matchMedia(NARROW_QUERY)
const mobileMql = window.matchMedia(MOBILE_QUERY)

const isNarrow = ref(narrowMql.matches)
const isMobile = ref(mobileMql.matches)

// Desktop preference only; small screens never overwrite it
const userCollapsed = ref(localStorage.getItem(STORAGE_KEY) === 'true')
// Tablet: temporary expansion over the content (not persisted)
const overlayExpanded = ref(false)
// Mobile: off-canvas drawer
const mobileNavOpen = ref(false)

narrowMql.addEventListener('change', (e) => {
  isNarrow.value = e.matches
  overlayExpanded.value = false
})

mobileMql.addEventListener('change', (e) => {
  isMobile.value = e.matches
  mobileNavOpen.value = false
})

watch(userCollapsed, (value) => {
  localStorage.setItem(STORAGE_KEY, String(value))
})

// Icon-only rail: forced on tablet unless temporarily expanded
const sidebarCollapsed = computed(() =>
  isNarrow.value ? !overlayExpanded.value : userCollapsed.value
)

// Expanded on a tablet: the sidebar floats over the page instead of pushing it
const sidebarOverlay = computed(() =>
  isNarrow.value && !isMobile.value && overlayExpanded.value
)

export function useLayout() {
  const toggleSidebar = () => {
    if (isNarrow.value) {
      overlayExpanded.value = !overlayExpanded.value
    } else {
      userCollapsed.value = !userCollapsed.value
    }
  }

  const openMobileNav = () => {
    mobileNavOpen.value = true
  }

  const closeMobileNav = () => {
    mobileNavOpen.value = false
  }

  // Dismiss any temporary state (tablet overlay, mobile drawer)
  const dismissOverlays = () => {
    overlayExpanded.value = false
    mobileNavOpen.value = false
  }

  return {
    isNarrow,
    isMobile,
    sidebarCollapsed,
    sidebarOverlay,
    mobileNavOpen,
    toggleSidebar,
    openMobileNav,
    closeMobileNav,
    dismissOverlays
  }
}
