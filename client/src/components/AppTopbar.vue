<template>
  <header class="topbar">
    <button
      class="menu-btn"
      type="button"
      :aria-label="t('nav.openMenu')"
      :aria-expanded="mobileNavOpen"
      aria-controls="app-sidebar"
      @click="openMobileNav"
    >
      <NavIcon name="menu" />
    </button>

    <div class="breadcrumb">
      <span class="crumb-root">{{ t('nav.companyName') }}</span>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <span class="crumb-current" aria-current="page">{{ pageTitle }}</span>
    </div>

    <div class="topbar-actions">
      <LanguageSwitcher />
      <ProfileMenu
        @show-profile-details="$emit('show-profile-details')"
        @show-tasks="$emit('show-tasks')"
      />
    </div>
  </header>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import NavIcon from './NavIcon.vue'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'
import { useI18n } from '../composables/useI18n'
import { useLayout } from '../composables/useLayout'

export default {
  name: 'AppTopbar',
  components: { NavIcon, LanguageSwitcher, ProfileMenu },
  emits: ['show-profile-details', 'show-tasks'],
  setup() {
    const { t } = useI18n()
    const { mobileNavOpen, openMobileNav } = useLayout()
    const route = useRoute()

    const pageTitle = computed(() => {
      const key = route.meta && route.meta.titleKey
      return key ? t(key) : t('nav.companyName')
    })

    return { t, pageTitle, mobileNavOpen, openMobileNav }
  }
}
</script>

<style scoped>
.topbar {
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-7);
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: saturate(180%) blur(8px);
  -webkit-backdrop-filter: saturate(180%) blur(8px);
  border-bottom: 1px solid var(--border);
}

.menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  margin-left: calc(-1 * var(--space-2));
  background: transparent;
  border: none;
  border-radius: var(--radius-sm);
  color: var(--slate-600);
  cursor: pointer;
}

.menu-btn:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  font-size: var(--text-base);
  white-space: nowrap;
}

.crumb-root {
  color: var(--text-muted);
}

.crumb-sep {
  color: var(--slate-300);
}

.crumb-current {
  color: var(--text);
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

@media (max-width: 1023px) {
  .topbar {
    padding: 0 var(--space-5);
  }
}

@media (max-width: 767px) {
  .topbar {
    padding: 0 var(--space-4);
  }

  .menu-btn {
    display: inline-flex;
  }

  .crumb-root,
  .crumb-sep {
    display: none;
  }

  .topbar-actions {
    gap: var(--space-2);
  }

  /* Icon-only controls on small screens */
  .topbar-actions :deep(.profile-name),
  .topbar-actions :deep(.language-label) {
    display: none;
  }
}
</style>
