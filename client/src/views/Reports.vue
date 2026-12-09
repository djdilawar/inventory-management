<template>
  <div class="reports">
    <div class="page-header">
      <h2>{{ t('reports.title') }}</h2>
      <p>{{ t('reports.subtitle') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('reports.loading') }}</div>
    <div v-else-if="error" class="error">{{ t(error) }}</div>
    <div v-else-if="isEmpty" class="loading">{{ t('reports.empty') }}</div>
    <div v-else>
      <!-- Quarterly Performance -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.quarterly.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.quarterly.quarter') }}</th>
                <th>{{ t('reports.quarterly.totalOrders') }}</th>
                <th>{{ t('reports.quarterly.totalRevenue') }}</th>
                <th>{{ t('reports.quarterly.avgOrderValue') }}</th>
                <th>{{ t('reports.quarterly.fulfillmentRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="q in quarterlyData" :key="q.quarter">
                <td><strong>{{ q.quarter }}</strong></td>
                <td>{{ formatCount(q.total_orders) }}</td>
                <td>{{ money(q.total_revenue) }}</td>
                <td>{{ money(q.avg_order_value) }}</td>
                <td>
                  <span :class="getFulfillmentClass(q.fulfillment_rate)">
                    {{ formatPercent(q.fulfillment_rate) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Monthly Trends Chart -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.trend.title') }}</h3>
        </div>
        <div class="chart-container">
          <div class="bar-chart" role="img" :aria-label="t('reports.trend.ariaLabel')">
            <div v-for="row in monthlyRows" :key="row.month" class="bar-wrapper">
              <div class="bar-container">
                <div
                  class="bar"
                  :style="{ height: row.barHeight + 'px' }"
                  :title="row.revenueText"
                ></div>
              </div>
              <div class="bar-label">{{ row.label }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Month-over-Month Comparison -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.mom.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.mom.month') }}</th>
                <th>{{ t('reports.mom.orders') }}</th>
                <th>{{ t('reports.mom.revenue') }}</th>
                <th>{{ t('reports.mom.change') }}</th>
                <th>{{ t('reports.mom.growthRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in monthlyRows" :key="row.month">
                <td><strong>{{ row.label }}</strong></td>
                <td>{{ row.ordersText }}</td>
                <td>{{ row.revenueText }}</td>
                <td>
                  <span v-if="row.changeText" :class="row.changeClass">{{ row.changeText }}</span>
                  <span v-else>-</span>
                </td>
                <td>
                  <span v-if="row.growthText" :class="row.changeClass">{{ row.growthText }}</span>
                  <span v-else>-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Summary Stats -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.summary.totalRevenue') }}</div>
          <div class="stat-value">{{ money(totalRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.summary.avgMonthlyRevenue') }}</div>
          <div class="stat-value">{{ money(avgMonthlyRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.summary.totalOrders') }}</div>
          <div class="stat-value">{{ formatCount(totalOrders) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.summary.bestQuarter') }}</div>
          <div class="stat-value">{{ bestQuarter || '-' }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'

const MAX_BAR_HEIGHT = 200

const toNumber = (value) => {
  const n = Number(value)
  return value === null || value === undefined || !Number.isFinite(n) ? null : n
}

export default {
  name: 'Reports',
  setup() {
    const { selectedLocation, selectedCategory, selectedStatus, getCurrentFilters } = useFilters()
    const { t, currentLocale, currentCurrency } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    const quarterlyData = ref([])
    const monthlyData = ref([])

    let requestId = 0

    const loadData = async () => {
      const id = ++requestId
      loading.value = true
      error.value = null
      try {
        const filters = getCurrentFilters()
        const [quarterly, monthly] = await Promise.all([
          api.getQuarterlyReports(filters),
          api.getMonthlyTrends(filters)
        ])
        if (id !== requestId) return
        quarterlyData.value = Array.isArray(quarterly) ? quarterly : []
        monthlyData.value = Array.isArray(monthly) ? monthly : []
      } catch (err) {
        if (id !== requestId) return
        error.value = 'reports.loadError'
        console.error('Failed to load reports:', err)
      } finally {
        if (id === requestId) loading.value = false
      }
    }

    onMounted(() => loadData())

    // Period filter intentionally does not apply to this page
    watch([selectedLocation, selectedCategory, selectedStatus], () => loadData())

    const intlLocale = computed(() => (currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'))

    const money = (value) => {
      const n = toNumber(value)
      return n === null ? t('reports.noData') : formatCurrency(n, currentCurrency.value)
    }

    const formatCount = (value) => {
      const n = toNumber(value)
      return n === null ? t('reports.noData') : n.toLocaleString(intlLocale.value)
    }

    const formatPercent = (value) => {
      const n = toNumber(value)
      if (n === null) return t('reports.noData')
      return n.toLocaleString(intlLocale.value, { maximumFractionDigits: 1 }) + '%'
    }

    // 'YYYY-MM' -> locale-aware short month label; falls back to the raw string
    const formatMonth = (monthStr) => {
      if (typeof monthStr !== 'string') return ''
      const match = /^(\d{4})-(\d{2})$/.exec(monthStr)
      if (!match) return monthStr
      const year = Number(match[1])
      const month = Number(match[2])
      if (month < 1 || month > 12) return monthStr
      const date = new Date(Date.UTC(year, month - 1, 1))
      if (isNaN(date.getTime())) return monthStr
      return new Intl.DateTimeFormat(intlLocale.value, {
        year: 'numeric',
        month: 'short',
        timeZone: 'UTC'
      }).format(date)
    }

    const getFulfillmentClass = (rate) => {
      const n = toNumber(rate)
      if (n === null) return 'badge'
      if (n >= 90) return 'badge success'
      if (n >= 75) return 'badge warning'
      return 'badge danger'
    }

    // Max revenue computed once, not per bar
    const maxRevenue = computed(() => {
      let max = 0
      for (const m of monthlyData.value) {
        const r = toNumber(m && m.revenue)
        if (r !== null && r > max) max = r
      }
      return max
    })

    const signedMoney = (change) => {
      if (change > 0) return '+' + money(change)
      if (change < 0) return '-' + money(Math.abs(change))
      return money(0)
    }

    const monthlyRows = computed(() => {
      const rows = monthlyData.value
      return rows.map((m, index) => {
        const revenue = toNumber(m.revenue)
        const prev = index > 0 ? toNumber(rows[index - 1].revenue) : null
        const hasChange = index > 0 && revenue !== null && prev !== null
        const change = hasChange ? revenue - prev : 0
        let growthText = ''
        if (hasChange) {
          if (prev === 0) {
            growthText = t('reports.mom.notAvailable')
          } else {
            const rate = (change / prev) * 100
            growthText = (rate > 0 ? '+' : '') + rate.toLocaleString(intlLocale.value, {
              minimumFractionDigits: 1,
              maximumFractionDigits: 1
            }) + '%'
          }
        }
        return {
          month: m.month,
          label: formatMonth(m.month),
          ordersText: formatCount(m.order_count),
          revenueText: money(m.revenue),
          barHeight: maxRevenue.value > 0 && revenue !== null
            ? (revenue / maxRevenue.value) * MAX_BAR_HEIGHT
            : 0,
          changeText: hasChange ? signedMoney(change) : '',
          growthText,
          changeClass: change > 0 ? 'positive-change' : change < 0 ? 'negative-change' : ''
        }
      })
    })

    const totalRevenue = computed(() =>
      monthlyData.value.reduce((sum, m) => sum + (toNumber(m.revenue) || 0), 0)
    )

    const avgMonthlyRevenue = computed(() =>
      monthlyData.value.length > 0 ? totalRevenue.value / monthlyData.value.length : 0
    )

    const totalOrders = computed(() =>
      monthlyData.value.reduce((sum, m) => sum + (toNumber(m.order_count) || 0), 0)
    )

    const bestQuarter = computed(() => {
      let best = ''
      let bestRevenue = 0
      for (const q of quarterlyData.value) {
        const r = toNumber(q.total_revenue)
        if (r !== null && r > bestRevenue) {
          bestRevenue = r
          best = q.quarter
        }
      }
      return best
    })

    const isEmpty = computed(() => quarterlyData.value.length === 0 && monthlyData.value.length === 0)

    return {
      t,
      loading,
      error,
      isEmpty,
      quarterlyData,
      monthlyRows,
      totalRevenue,
      avgMonthlyRevenue,
      totalOrders,
      bestQuarter,
      money,
      formatCount,
      formatPercent,
      getFulfillmentClass
    }
  }
}
</script>

<style scoped>
.reports {
  padding: 0;
}

.reports-table {
  width: 100%;
}

.chart-container {
  padding: 2rem 1rem;
  min-height: 300px;
  overflow-x: auto;
}

.bar-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 250px;
  gap: 0.5rem;
}

.bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  min-width: 0;
  max-width: 80px;
}

.bar-container {
  height: 200px;
  display: flex;
  align-items: flex-end;
  width: 100%;
}

.bar {
  width: 100%;
  background: linear-gradient(to top, var(--blue-500), var(--blue-400));
  border-radius: 4px 4px 0 0;
  transition: all 0.3s;
  cursor: pointer;
}

.bar:hover {
  background: linear-gradient(to top, var(--blue-600), var(--blue-500));
}

.bar-label {
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: var(--slate-500);
  text-align: center;
  transform: rotate(-45deg);
  white-space: nowrap;
  margin-top: 1.5rem;
}

.stats-grid {
  margin-top: var(--space-6);
  margin-bottom: 0;
}

.positive-change {
  color: var(--green-600);
  font-weight: 600;
}

.negative-change {
  color: var(--red-600);
  font-weight: 600;
}

.loading {
  text-align: center;
  padding: 3rem;
  color: var(--slate-500);
}

.error {
  background: var(--red-100);
  color: var(--red-800);
  padding: 1rem;
  border-radius: var(--radius);
  margin: 1rem 0;
}
</style>
