import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

function CallVolumeChart({ data, type }) {
  const isHistorical = type === 'historical';
  
  // 시간 라벨 포맷팅
  const labels = data.map(r => {
    const hour = r.hour || '';
    return `${hour.slice(0, 2)}:00`;
  });
  
  // 콜량 데이터
  const callData = data.map(r => 
    isHistorical ? (r.call_count || 0) : (r.predicted_call_count || 0)
  );
  
  // 응대 데이터
  const answeredData = data.map(r => 
    isHistorical ? (r.answered_count || 0) : (r.predicted_answered_count || 0)
  );
  
  // 상담사 수 데이터
  const agentData = data.map(r => 
    isHistorical ? (r.agent_count || 0) : (r.predicted_agent_count || 0)
  );
  
  // 평균 대기시간 데이터
  const waitTimeData = data.map(r => 
    isHistorical ? (r.avg_wait_time || 0) : (r.predicted_avg_wait_time || 0)
  );
  
  const chartData = {
    labels,
    datasets: [
      {
        label: isHistorical ? '호출 건수' : '예측 호출 건수',
        data: callData,
        borderColor: isHistorical ? 'rgb(59, 130, 246)' : 'rgb(249, 115, 22)',
        backgroundColor: isHistorical ? 'rgba(59, 130, 246, 0.1)' : 'rgba(249, 115, 22, 0.1)',
        fill: true,
        tension: 0.3,
        pointRadius: 4,
        pointHoverRadius: 6,
        yAxisID: 'y',
      },
      {
        label: isHistorical ? '응대 건수' : '예측 응대 건수',
        data: answeredData,
        borderColor: isHistorical ? 'rgb(16, 185, 129)' : 'rgb(234, 179, 8)',
        backgroundColor: 'transparent',
        tension: 0.3,
        pointRadius: 3,
        pointHoverRadius: 5,
        borderDash: [5, 5],
        yAxisID: 'y',
      },
      {
        label: isHistorical ? '상담사 수' : '예측 상담사 수',
        data: agentData,
        borderColor: 'rgb(139, 92, 246)',
        backgroundColor: 'transparent',
        tension: 0.3,
        pointRadius: 3,
        pointHoverRadius: 5,
        borderWidth: 2,
        yAxisID: 'y',
      },
      {
        label: isHistorical ? '평균 대기시간(초)' : '예측 대기시간(초)',
        data: waitTimeData,
        borderColor: 'rgb(239, 68, 68)',
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        tension: 0.3,
        pointRadius: 3,
        pointHoverRadius: 5,
        borderWidth: 2,
        borderDash: [3, 3],
        yAxisID: 'y1',
      },
    ],
  };
  
  const options = {
    responsive: true,
    maintainAspectRatio: true,
    aspectRatio: 2.5,
    plugins: {
      legend: {
        position: 'top',
      },
      tooltip: {
        mode: 'index',
        intersect: false,
        callbacks: {
          label: function(context) {
            const datasetLabel = context.dataset.label;
            if (datasetLabel.includes('대기시간')) {
              return `${datasetLabel}: ${context.parsed.y.toLocaleString()}초`;
            } else if (datasetLabel.includes('상담사')) {
              return `${datasetLabel}: ${context.parsed.y.toLocaleString()}명`;
            }
            return `${datasetLabel}: ${context.parsed.y.toLocaleString()}건`;
          }
        }
      },
    },
    scales: {
      x: {
        grid: {
          display: false,
        },
      },
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        beginAtZero: true,
        grid: {
          color: 'rgba(0, 0, 0, 0.05)',
        },
        ticks: {
          callback: function(value) {
            return value.toLocaleString();
          }
        },
        title: {
          display: true,
          text: '건수 / 상담사 수',
          color: 'rgb(107, 114, 128)',
        },
      },
      y1: {
        type: 'linear',
        display: true,
        position: 'right',
        beginAtZero: true,
        grid: {
          drawOnChartArea: false,
        },
        ticks: {
          callback: function(value) {
            return value + '초';
          }
        },
        title: {
          display: true,
          text: '평균 대기시간',
          color: 'rgb(239, 68, 68)',
        },
      },
    },
    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false,
    },
  };
  
  return (
    <div className="w-full">
      <Line data={chartData} options={options} />
    </div>
  );
}

export default CallVolumeChart;
