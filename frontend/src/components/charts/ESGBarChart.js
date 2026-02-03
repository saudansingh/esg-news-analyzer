import React, { useRef, useEffect } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, BarController } from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, BarController);

const ESGBarChart = ({ data }) => {
  const canvasRef = useRef(null);
  const chartRef = useRef(null);
  
  useEffect(() => {
    if (!canvasRef.current || !data) return;
    
    // Destroy existing chart if it exists
    if (chartRef.current) {
      chartRef.current.destroy();
    }
    
    const ctx = canvasRef.current.getContext('2d');
    chartRef.current = new ChartJS(ctx, {
      type: 'bar',
      data: {
        labels: ['Environmental', 'Social', 'Governance'],
        datasets: [{
          label: 'Number of Articles',
          data: [data.environmental || 0, data.social || 0, data.governance || 0],
          backgroundColor: ['#3b82f6', '#8b5cf6', '#f97316'],
          borderColor: ['#1d4ed8', '#6d28d9', '#ea580c'],
          borderWidth: 2,
          borderRadius: 8,
          hoverBackgroundColor: ['#2563eb', '#7c3aed', '#ea580c']
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              stepSize: 1,
              color: '#fff',
              font: {
                size: 12
              }
            },
            grid: {
              color: 'rgba(255, 255, 255, 0.1)',
              drawBorder: false
            }
          },
          x: {
            ticks: {
              color: '#fff',
              font: {
                size: 14,
                weight: 'bold'
              }
            },
            grid: {
              display: false
            }
          }
        },
        plugins: {
          legend: {
            display: false
          },
          tooltip: {
            callbacks: {
              label: function(context) {
                const value = context.parsed.y;
                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0;
                return `Articles: ${value} (${percentage}%)`;
              }
            }
          }
        },
        animation: {
          duration: 1000,
          easing: 'easeInOutQuart'
        }
      }
    });
    
    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
      }
    };
  }, [data]);

  return (
    <div className="chart-container">
      {data && (data.environmental > 0 || data.social > 0 || data.governance > 0) ? (
        <canvas ref={canvasRef} />
      ) : (
        <div className="flex items-center justify-center h-full text-gray-400">
          <div className="text-center">
            <div className="text-6xl mb-4">📈</div>
            <p className="text-lg font-medium">No ESG data available</p>
            <p className="text-sm mt-2">No articles categorized yet</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default ESGBarChart;
