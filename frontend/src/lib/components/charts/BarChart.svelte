<!-- Bar Chart Component -->
<script lang="ts">
  import { fade } from 'svelte/transition';
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables, type ChartConfiguration, type ChartData } from 'chart.js';

  Chart.register(...registerables);

  interface Props {
    data: {
      labels: string[];
      datasets: Array<{
        label: string;
        data: number[];
        backgroundColor?: string | string[];
        borderColor?: string | string[];
        borderWidth?: number;
      }>;
    };
    height?: number;
    showLegend?: boolean;
    horizontal?: boolean;
  }

  let {
    data,
    height = 300,
    showLegend = true,
    horizontal = false,
  }: Props = $props();

  let canvasElement: HTMLCanvasElement;
  let chartInstance: Chart<'bar'> | null = null;

  const chartOptions: ChartConfiguration<'bar'>['options'] = {
    indexAxis: horizontal ? 'y' : 'x',
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: showLegend,
        position: 'top',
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
            const label = context.dataset.label || '';
            const value = new Intl.NumberFormat('pt-BR', {
              style: 'currency',
              currency: 'BRL',
            }).format((context.parsed.y || context.parsed.x) as number);
            return `${label}: ${value}`;
          },
        },
      },
    },
    scales: {
      x: {
        grid: {
          color: 'rgba(75, 85, 99, 0.3)',
          drawBorder: false,
        },
        ticks: {
          color: '#9ca3af',
          font: {
            size: 11,
          },
          callback: function(value) {
            if (!horizontal) {
              return new Intl.NumberFormat('pt-BR', {
                style: 'currency',
                currency: 'BRL',
                notation: 'compact',
              }).format(Number(value));
            }
            return value;
          },
        },
      },
      y: {
        grid: {
          color: 'rgba(75, 85, 99, 0.3)',
          drawBorder: false,
        },
        ticks: {
          color: '#9ca3af',
          font: {
            size: 11,
          },
          callback: function(value) {
            if (horizontal) {
              return new Intl.NumberFormat('pt-BR', {
                style: 'currency',
                currency: 'BRL',
                notation: 'compact',
              }).format(Number(value));
            }
            return value;
          },
        },
      },
    },
    animation: {
      duration: 1000,
      easing: 'easeInOutQuart',
    },
    interaction: {
      intersect: false,
      mode: 'index',
    },
  };

  onMount(() => {
    if (canvasElement) {
      const config: ChartConfiguration<'bar'> = {
        type: 'bar',
        data: data as ChartData<'bar'>,
        options: chartOptions,
      };
      chartInstance = new Chart(canvasElement, config);
    }
  });

  $effect(() => {
    if (chartInstance) {
      chartInstance.data = data as ChartData<'bar'>;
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
