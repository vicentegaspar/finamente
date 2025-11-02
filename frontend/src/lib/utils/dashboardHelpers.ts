/**
 * Dashboard helper functions for data transformation and formatting.
 */
import { format, startOfMonth, endOfMonth, subMonths, startOfYear, endOfYear, subYears } from 'date-fns';

/**
 * Format currency value to Brazilian Real.
 */
export function formatCurrency(value: number): string {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency: 'BRL',
  }).format(value);
}

/**
 * Format date to Brazilian format.
 */
export function formatDate(dateString: string): string {
  if (!dateString) return '';
  try {
    const date = new Date(dateString);
    return format(date, 'dd/MM/yyyy');
  } catch {
    return dateString;
  }
}

/**
 * Format date to short Brazilian format.
 */
export function formatDateShort(dateString: string): string {
  if (!dateString) return '';
  try {
    const date = new Date(dateString);
    return format(date, 'dd/MM');
  } catch {
    return dateString;
  }
}

/**
 * Calculate percentage change between two values.
 */
export function calculatePercentageChange(current: number, previous: number): number {
  if (previous === 0) return current > 0 ? 100 : 0;
  return ((current - previous) / previous) * 100;
}

/**
 * Get date range for preset filters.
 */
export function getDateRangePreset(preset: 'thisMonth' | 'lastMonth' | 'thisYear' | 'lastYear' | 'allTime'): {
  startDate: string | null;
  endDate: string | null;
} {
  const today = new Date();

  switch (preset) {
    case 'thisMonth':
      return {
        startDate: format(startOfMonth(today), 'yyyy-MM-dd'),
        endDate: format(endOfMonth(today), 'yyyy-MM-dd'),
      };
    case 'lastMonth':
      const lastMonth = subMonths(today, 1);
      return {
        startDate: format(startOfMonth(lastMonth), 'yyyy-MM-dd'),
        endDate: format(endOfMonth(lastMonth), 'yyyy-MM-dd'),
      };
    case 'thisYear':
      return {
        startDate: format(startOfYear(today), 'yyyy-MM-dd'),
        endDate: format(endOfYear(today), 'yyyy-MM-dd'),
      };
    case 'lastYear':
      const lastYear = subYears(today, 1);
      return {
        startDate: format(startOfYear(lastYear), 'yyyy-MM-dd'),
        endDate: format(endOfYear(lastYear), 'yyyy-MM-dd'),
      };
    case 'allTime':
      return {
        startDate: null,
        endDate: null,
      };
    default:
      return {
        startDate: null,
        endDate: null,
      };
  }
}

/**
 * Transform evolution data for line chart.
 */
export function transformEvolutionData(evolution: Array<{ period: string; income: number; expense: number }>) {
  return {
    labels: evolution.map((item) => formatDateShort(item.period)),
    datasets: [
      {
        label: 'Receitas',
        data: evolution.map((item) => item.income),
        borderColor: '#10b981',
        backgroundColor: 'rgba(16, 185, 129, 0.1)',
        tension: 0.4,
        fill: true,
      },
      {
        label: 'Despesas',
        data: evolution.map((item) => item.expense),
        borderColor: '#ef4444',
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        tension: 0.4,
        fill: true,
      },
    ],
  };
}

/**
 * Transform category distribution data for doughnut chart.
 */
export function transformCategoryDistributionData(
  distribution: Array<{ category_name: string; total: number }>,
  limit: number = 10
) {
  const sorted = distribution
    .slice()
    .sort((a, b) => b.total - a.total)
    .slice(0, limit);

  // Generate colors dynamically
  const colors = generateChartColors(sorted.length);

  return {
    labels: sorted.map((item) => item.category_name),
    datasets: [
      {
        label: 'Valor',
        data: sorted.map((item) => item.total),
        backgroundColor: colors.background,
        borderColor: colors.border,
        borderWidth: 2,
      },
    ],
  };
}

/**
 * Transform data for bar chart comparison.
 */
export function transformBarChartData(labels: string[], datasets: Array<{ label: string; data: number[]; color: string }>) {
  return {
    labels,
    datasets: datasets.map((dataset) => ({
      label: dataset.label,
      data: dataset.data,
      backgroundColor: dataset.color,
      borderColor: dataset.color,
      borderWidth: 1,
    })),
  };
}

/**
 * Generate chart colors for categories.
 */
export function generateChartColors(count: number): { background: string[]; border: string[] } {
  const colors = [
    { bg: 'rgba(59, 130, 246, 0.8)', border: 'rgba(59, 130, 246, 1)' }, // blue
    { bg: 'rgba(16, 185, 129, 0.8)', border: 'rgba(16, 185, 129, 1)' }, // green
    { bg: 'rgba(245, 158, 11, 0.8)', border: 'rgba(245, 158, 11, 1)' }, // amber
    { bg: 'rgba(239, 68, 68, 0.8)', border: 'rgba(239, 68, 68, 1)' }, // red
    { bg: 'rgba(139, 92, 246, 0.8)', border: 'rgba(139, 92, 246, 1)' }, // violet
    { bg: 'rgba(236, 72, 153, 0.8)', border: 'rgba(236, 72, 153, 1)' }, // pink
    { bg: 'rgba(34, 197, 94, 0.8)', border: 'rgba(34, 197, 94, 1)' }, // emerald
    { bg: 'rgba(249, 115, 22, 0.8)', border: 'rgba(249, 115, 22, 1)' }, // orange
    { bg: 'rgba(14, 165, 233, 0.8)', border: 'rgba(14, 165, 233, 1)' }, // sky
    { bg: 'rgba(168, 85, 247, 0.8)', border: 'rgba(168, 85, 247, 1)' }, // purple
  ];

  const background: string[] = [];
  const border: string[] = [];

  for (let i = 0; i < count; i++) {
    const color = colors[i % colors.length];
    background.push(color.bg);
    border.push(color.border);
  }

  return { background, border };
}

/**
 * Debounce function for filter updates.
 */
export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: ReturnType<typeof setTimeout> | null = null;

  return function executedFunction(...args: Parameters<T>) {
    const later = () => {
      timeout = null;
      func(...args);
    };

    if (timeout) {
      clearTimeout(timeout);
    }
    timeout = setTimeout(later, wait);
  };
}

