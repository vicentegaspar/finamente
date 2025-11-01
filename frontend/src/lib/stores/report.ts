/**
 * Store de relatórios financeiros Svelte.
 */
import { writable } from 'svelte/store';
import type {
  SummaryResponse,
  EvolutionResponse,
  CategoryDistributionResponse,
  UpcomingDueResponse,
  OverdueResponse,
} from '../../types';

function createReportStore() {
  const { subscribe: subscribeSummary, set: setSummary } = writable<SummaryResponse | null>(null);
  const { subscribe: subscribeEvolution, set: setEvolution } = writable<EvolutionResponse[]>([]);
  const { subscribe: subscribeCategoryDistribution, set: setCategoryDistribution } =
    writable<CategoryDistributionResponse[]>([]);
  const { subscribe: subscribeUpcomingDue, set: setUpcomingDue } =
    writable<UpcomingDueResponse[]>([]);
  const { subscribe: subscribeOverdue, set: setOverdue } = writable<OverdueResponse[]>([]);

  return {
    // Summary
    subscribeSummary,
    setSummary,
    clearSummary: () => setSummary(null),

    // Evolution
    subscribeEvolution,
    setEvolution,
    clearEvolution: () => setEvolution([]),

    // Category Distribution
    subscribeCategoryDistribution,
    setCategoryDistribution,
    clearCategoryDistribution: () => setCategoryDistribution([]),

    // Upcoming Due
    subscribeUpcomingDue,
    setUpcomingDue,
    clearUpcomingDue: () => setUpcomingDue([]),

    // Overdue
    subscribeOverdue,
    setOverdue,
    clearOverdue: () => setOverdue([]),

    // Clear all
    clearAll: () => {
      setSummary(null);
      setEvolution([]);
      setCategoryDistribution([]);
      setUpcomingDue([]);
      setOverdue([]);
    },
  };
}

export const reportStore = createReportStore();

