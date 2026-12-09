<template>
  <div class="sidebar-slot">
    <div
      v-if="mobileNavOpen || sidebarOverlay"
      class="sidebar-backdrop"
      aria-hidden="true"
      @click="dismissOverlays"
    ></div>

    <aside
      id="app-sidebar"
      :class="['sidebar', {
        collapsed: sidebarCollapsed,
        'overlay-expanded': sidebarOverlay,
        'mobile-open': mobileNavOpen
      }]"
    >
      <div class="sidebar-brand">
        <div class="brand-mark">
          <NavIcon name="logo" :size="20" />
        </div>
        <div class="brand-text">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </div>
        <button
          class="mobile-close"
          type="button"
          :aria-label="t('nav.closeMenu')"
          @click="closeMobileNav"
        >
          <NavIcon name="x" :size="18" />
        </button>
      </div>

      <nav class="sidebar-nav" :aria-label="t('nav.mainMenu')">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          active-class=""
          exact-active-class="active"
          :aria-describedby="tooltip && tooltip.key === item.to ? 'sidebar-tooltip' : null"
          @mouseenter="showTooltip($event, item.to, t(item.labelKey))"
          @mouseleave="hideTooltip"
          @focus="showTooltip($event, item.to, t(item.labelKey))"
          @blur="hideTooltip"
        >
          <NavIcon :name="item.icon" />
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button
          class="collapse-btn"
          type="button"
          :aria-expanded="!sidebarCollapsed"
          aria-controls="app-sidebar"
          :aria-label="sidebarCollapsed ? t('nav.expand') : t('nav.collapse')"
          @mouseenter="showTooltip($event, 'toggle', t('nav.expand'))"
          @mouseleave="hideTooltip"
          @focus="showTooltip($event, 'toggle', t('nav.expand'))"
          @blur="hideTooltip"
          @click="onToggle"
        >
          <NavIcon :name="sidebarCollapsed ? 'chevron-right' : 'chevron-left'" :size="18" />
          <span class="nav-label">{{ sidebarCollapsed ? t('nav.expand') : t('nav.collapse') }}</span>
        </button>
      </div>
    </aside>

    <div
      v-if="tooltip"
      id="sidebar-tooltip"
      class="rail-tooltip"
      role="tooltip"
      :style="{ top: tooltip.top + 'px' }"
    >
      {{ tooltip.text }}
    </div>
  </div>
</template>

<script>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import NavIcon from './NavIcon.vue'
import { useI18n } from '../composables/useI18n'
import { useLayout } from '../composables/useLayout'

const NAV_ITEMS = [
  { to: '/', labelKey: 'nav.overview', icon: 'dashboard' },
  { to: '/inventory', labelKey: 'nav.inventory', icon: 'package' },
  { to: '/orders', labelKey: 'nav.orders', icon: 'clipboard-list' },
  { to: '/spending', labelKey: 'nav.finance', icon: 'wallet' },
  { to: '/demand', labelKey: 'nav.demandForecast', icon: 'trending-up' },
  { to: '/reports', labelKey: 'nav.reports', icon: 'bar-chart' },
  { to: '/backlog', labelKey: 'nav.backlog', icon: 'alert-triangle' }
]

export default {
  name: 'AppSidebar',
  components: { NavIcon },
  setup() {
    const { t } = useI18n()
    const {
      isMobile,
      sidebarCollapsed,
      sidebarOverlay,
      mobileNavOpen,
      toggleSidebar,
      closeMobileNav,
      dismissOverlays
    } = useLayout()
    const route = useRoute()

    // Tooltip for the icon-only rail. Rendered outside the scrolling <aside>
    // with position: fixed so the sidebar's overflow never clips it.
    const tooltip = ref(null)

    const showTooltip = (event, key, text) => {
      if (!sidebarCollapsed.value || isMobile.value) return
      const rect = event.currentTarget.getBoundingClientRect()
      tooltip.value = { key, text, top: rect.top + rect.height / 2 }
    }

    const hideTooltip = () => {
      tooltip.value = null
    }

    const onToggle = () => {
      hideTooltip()
      toggleSidebar()
    }

    // Leaving a page closes the drawer / tablet overlay
    watch(() => route.path, () => {
      dismissOverlays()
      hideTooltip()
    })

    // Expanding the rail makes the tooltip redundant
    watch(sidebarCollapsed, (collapsed) => {
      if (!collapsed) hideTooltip()
    })

    const onKeydown = (event) => {
      if (event.key === 'Escape' && (mobileNavOpen.value || sidebarOverlay.value)) {
        dismissOverlays()
      }
    }

    onMounted(() => window.addEventListener('keydown', onKeydown))
    onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))

    return {
      t,
      navItems: NAV_ITEMS,
      sidebarCollapsed,
      sidebarOverlay,
      mobileNavOpen,
      tooltip,
      showTooltip,
      hideTooltip,
      onToggle,
      closeMobileNav,
      dismissOverlays
    }
  }
}
</script>

<style scoped>
.sidebar-slot {
  flex-shrink: 0;
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  width: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  color: var(--sidebar-fg);
  border-right: 1px solid var(--sidebar-border);
  z-index: var(--z-sidebar);
  transition: width 200ms ease;
  overflow: hidden;
}

.sidebar.collapsed {
  width: var(--sidebar-collapsed);
}

/* ---- Brand ---- */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-5);
  border-bottom: 1px solid var(--sidebar-border);
  flex-shrink: 0;
}

.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: var(--radius);
  background: linear-gradient(135deg, var(--blue-500), var(--blue-700));
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.25;
}

.brand-name {
  font-size: var(--text-md);
  font-weight: 650;
  color: #ffffff;
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--sidebar-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mobile-close {
  display: none;
  margin-left: auto;
  background: transparent;
  border: none;
  color: var(--sidebar-muted);
  padding: var(--space-1);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

/* ---- Nav ---- */
.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: var(--space-4) var(--space-3);
  overflow-y: auto;
}

.nav-item,
.collapse-btn {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 var(--space-3);
  border-radius: var(--radius);
  color: var(--sidebar-muted);
  text-decoration: none;
  font-size: var(--text-base);
  font-weight: 500;
  white-space: nowrap;
  transition: background-color var(--transition), color var(--transition);
}

.nav-item:hover,
.collapse-btn:hover {
  background: var(--sidebar-hover-bg);
  color: var(--sidebar-fg);
}

.nav-item.active {
  background: var(--sidebar-active-bg);
  color: var(--sidebar-active-fg);
}

.nav-item.active::before {
  content: '';
  position: absolute;
  left: calc(-1 * var(--space-3));
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--sidebar-accent);
}

.nav-item.active .nav-icon {
  color: var(--blue-400);
}

.nav-item:focus-visible,
.collapse-btn:focus-visible,
.mobile-close:focus-visible {
  outline: 2px solid var(--blue-400);
  outline-offset: -2px;
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
  transition: opacity 150ms ease;
}

/* ---- Footer ---- */
.sidebar-footer {
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}

.collapse-btn {
  width: 100%;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: var(--text-sm);
}

/* ---- Collapsed rail ---- */
.sidebar.collapsed .sidebar-brand {
  padding: 0;
  justify-content: center;
}

.sidebar.collapsed .brand-text,
.sidebar.collapsed .nav-label {
  opacity: 0;
  width: 0;
  pointer-events: none;
}

.sidebar.collapsed .nav-item,
.sidebar.collapsed .collapse-btn {
  justify-content: center;
  padding: 0;
  gap: 0;
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: var(--backdrop);
  z-index: calc(var(--z-sidebar) - 1);
  animation: fade-in 180ms ease;
}

@keyframes fade-in {
  from { opacity: 0; }
}

/* ---- Rail tooltip ---- */
.rail-tooltip {
  position: fixed;
  left: calc(var(--sidebar-collapsed) + var(--space-2));
  transform: translateY(-50%);
  z-index: var(--z-dropdown);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  background: var(--slate-800);
  color: #ffffff;
  font-size: var(--text-sm);
  font-weight: 500;
  white-space: nowrap;
  box-shadow: var(--shadow-md);
  pointer-events: none;
  animation: tooltip-in 120ms ease;
}

.rail-tooltip::before {
  content: '';
  position: absolute;
  right: 100%;
  top: 50%;
  transform: translateY(-50%);
  border: 5px solid transparent;
  border-right-color: var(--slate-800);
}

@keyframes tooltip-in {
  from { opacity: 0; transform: translate(-4px, -50%); }
}

/* ---- Tablet: icon rail by default, expansion floats over the page ---- */
@media (min-width: 768px) and (max-width: 1023px) {
  .sidebar-slot {
    width: var(--sidebar-collapsed);
  }

  .sidebar.overlay-expanded {
    position: fixed;
    left: 0;
    top: 0;
    width: var(--sidebar-width);
    box-shadow: var(--shadow-lg);
  }
}

/* ---- Mobile drawer ---- */
@media (max-width: 767px) {
  .sidebar,
  .sidebar.collapsed {
    position: fixed;
    left: 0;
    top: 0;
    width: 272px;
    transform: translateX(-100%);
    transition: transform 220ms ease;
    box-shadow: none;
  }

  .sidebar.mobile-open {
    transform: translateX(0);
    box-shadow: var(--shadow-lg);
  }

  /* Always show full labels inside the drawer */
  .sidebar.collapsed .sidebar-brand {
    padding: 0 var(--space-5);
    justify-content: flex-start;
  }

  .sidebar.collapsed .brand-text,
  .sidebar.collapsed .nav-label {
    opacity: 1;
    width: auto;
    pointer-events: auto;
  }

  .sidebar.collapsed .nav-item {
    justify-content: flex-start;
    padding: 0 var(--space-3);
    gap: var(--space-3);
  }

  .mobile-close {
    display: inline-flex;
  }

  .sidebar-footer {
    display: none;
  }
}
</style>
