<!-- Doughnut Chart Component -->
<script lang="ts">
  import { fade } from 'svelte/transition';
  import { onMount, onDestroy } from 'svelte';
  import { Chart, ArcElement, Tooltip, Legend, registerables, type ChartConfiguration, type ChartData } from 'chart.js';

  Chart.register(...registerables);
  Chart.register(ArcElement, Tooltip, Legend);

  interface Props {
    data: {
      labels: string[];
      datasets: Array<{
        label: string;
        data: number[];
        backgroundColor?: string[];
        borderColor?: string[];
        borderWidth?: number;
      }>;
    };
    height?: number;
    showLegend?: boolean;
    cutout?: string;
  }

  let {
    data,
    height = 300,
    showLegend = true,
    cutout = '60%',
  }: Props = $props();

  let canvasElement: HTMLCanvasElement;
  let chartInstance: Chart<'doughnut'> | null = null;

  const chartOptions: ChartConfiguration<'doughnut'>['options'] = {
    responsive: true,
    maintainAspectRatio: false,
    cutout,
    plugins: {
      legend: {
        display: showLegend,
        position: 'right',
        labels: {
          color: '#e5e7eb',
          font: {
            size: 12,
          },
          usePointStyle: true,
          padding: 15,
        },
      },
      tooltip: {
        backgroundColor: 'rgba(31, 41, 55, 0.95)',
        titleColor: '#f3f4f6',
        bodyColor: '#e5e7eb',
        borderColor: '#4b5563',
        borderWidth: 1,
        cornerRadius: 8,
        padding: 12,
        displayColors: true,
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = new Intl.NumberFormat('pt-BR', {
              style: 'currency',
              currency: 'BRL',
            }).format(context.parsed);
            const total = (context.dataset.data as number[]).reduce((a, b) => a + b, 0);
            const percentage = ((context.parsed / total) * 100).toFixed(1);
            return `${label}: ${value} (${percentage}%)`;
          },
        },
      },
    },
    animation: {
      animateRotate: true,
      animateScale: true,
      duration: 1000,
      easing: 'easeInOutQuart',
    },
    interaction: {
      intersect: false,
    },
  };

  onMount(() => {
    if (canvasElement) {
      const config: ChartConfiguration<'doughnut'> = {
        type: 'doughnut',
        data: data as ChartData<'doughnut'>,
        options: chartOptions,
      };
      chartInstance = new Chart(canvasElement, config);
    }
  });

  $effect(() => {
    if (chartInstance) {
      chartInstance.data = data as ChartData<'doughnut'>;
      if (chartOptions.plugins?.legend) {
        chartOptions.plugins.legend.display = showLegend;
      }
      chartInstance.update();
    }
  });

  $effect(() => {
    if (chartInstance && chartOptions.cutout !== undefined) {
      chartOptions.cutout = cutout;
      chartInstance.update();
    }
  });

  onDestroy(() => {
    if (chartInstance) {
      chartInstance.destroy();
      chartInstance = null;
    }
  });
</script>

<div class="w-full" style="height: {height}px;" transition:fade={{ duration: 300 }}>
  <canvas bind:this={canvasElement}></canvas>
</div>
