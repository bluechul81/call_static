import React, { useState } from 'react';
import DatePicker from 'react-datepicker';
import { format, addDays } from 'date-fns';
import { ko } from 'date-fns/locale';
import { predictionApi, statisticsApi } from '../services/api';
import { Line, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import 'react-datepicker/dist/react-datepicker.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const BUSINESS_HOURS = [
  { value: '0900', label: '09:00' },
  { value: '1000', label: '10:00' },
  { value: '1100', label: '11:00' },
  { value: '1200', label: '12:00' },
  { value: '1300', label: '13:00' },
  { value: '1400', label: '14:00' },
  { value: '1500', label: '15:00' },
  { value: '1600', label: '16:00' },
  { value: '1700', label: '17:00' },
];

function ComparePage() {
  const [predictionDate, setPredictionDate] = useState(addDays(new Date(), 7));
  const [historicalDate, setHistoricalDate] = useState(new Date('2025-01-15'));
  const [comparisonData, setComparisonData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const handleCompare = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // 예측 데이터 조회
      const predDateStr = format(predictionDate, 'yyyy-MM-dd');
      const predResponse = await predictionApi.getDaily(predDateStr);
      
      // 과거 데이터 조회
      const histDateStr = format(historicalDate, 'yyyy-MM-dd');
      const histResponse = await statisticsApi.getDaily(histDateStr);
      
      setComparisonData({
        prediction: predResponse.data,
        historical: histResponse.data,
      });
    } catch (err) {
      console.error('비교 조회 실패:', err);
      setError('데이터 조회에 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };
  
  // 비교 차트 데이터 생성 (콜량, 응대, 상담사 수)
  const getComparisonChartData = () => {
    if (!comparisonData) return null;
    
    const { prediction, historical } = comparisonData;
    const predRecords = prediction?.records || [];
    const histRecords = historical?.records || [];
    
    const labels = BUSINESS_HOURS.map(h => h.label);
    
    const histCallData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = histRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.call_count || 0;
    });
    
    const predCallData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = predRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.predicted_call_count || 0;
    });
    
    const histAnsweredData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = histRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.answered_count || 0;
    });
    
    const predAnsweredData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = predRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.predicted_answered_count || 0;
    });
    
    const histAgentData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = histRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.agent_count || 0;
    });
    
    const predAgentData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = predRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.predicted_agent_count || 0;
    });
    
    return {
      labels,
      datasets: [
        {
          label: `과거 호출 (${historical?.date || ''})`,
          data: histCallData,
          borderColor: 'rgb(59, 130, 246)',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.3,
          fill: true,
        },
        {
          label: `과거 응대`,
          data: histAnsweredData,
          borderColor: 'rgb(16, 185, 129)',
          backgroundColor: 'transparent',
          tension: 0.3,
          borderDash: [5, 5],
        },
        {
          label: `과거 상담사 수`,
          data: histAgentData,
          borderColor: 'rgb(139, 92, 246)',
          backgroundColor: 'transparent',
          tension: 0.3,
          borderWidth: 2,
        },
        {
          label: `예측 호출 (${prediction?.date || ''})`,
          data: predCallData,
          borderColor: 'rgb(249, 115, 22)',
          backgroundColor: 'rgba(249, 115, 22, 0.1)',
          tension: 0.3,
          fill: true,
        },
        {
          label: `예측 응대`,
          data: predAnsweredData,
          borderColor: 'rgb(234, 179, 8)',
          backgroundColor: 'transparent',
          tension: 0.3,
          borderDash: [5, 5],
        },
        {
          label: `예측 상담사 수`,
          data: predAgentData,
          borderColor: 'rgb(192, 132, 252)',
          backgroundColor: 'transparent',
          tension: 0.3,
          borderWidth: 2,
        },
      ],
    };
  };
  
  // 평균 대기시간 비교 차트
  const getWaitTimeComparisonData = () => {
    if (!comparisonData) return null;
    
    const { prediction, historical } = comparisonData;
    const predRecords = prediction?.records || [];
    const histRecords = historical?.records || [];
    
    const labels = BUSINESS_HOURS.map(h => h.label);
    
    const histWaitData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = histRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.avg_wait_time || 0;
    });
    
    const predWaitData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = predRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.predicted_avg_wait_time || 0;
    });
    
    return {
      labels,
      datasets: [
        {
          label: `과거 대기시간`,
          data: histWaitData,
          backgroundColor: 'rgba(59, 130, 246, 0.7)',
        },
        {
          label: `예측 대기시간`,
          data: predWaitData,
          backgroundColor: 'rgba(249, 115, 22, 0.7)',
        },
      ],
    };
  };
  
  // 상담사 수 비교 차트
  const getAgentComparisonData = () => {
    if (!comparisonData) return null;
    
    const { prediction, historical } = comparisonData;
    const predRecords = prediction?.records || [];
    const histRecords = historical?.records || [];
    
    const labels = BUSINESS_HOURS.map(h => h.label);
    
    const histAgentData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = histRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.agent_count || 0;
    });
    
    const predAgentData = labels.map(label => {
      const hour = label.replace(':', '') + '00';
      const record = predRecords.find(r => r.hour === hour.slice(0, 4));
      return record?.predicted_agent_count || 0;
    });
    
    return {
      labels,
      datasets: [
        {
          label: `과거 상담사 수`,
          data: histAgentData,
          backgroundColor: 'rgba(59, 130, 246, 0.7)',
        },
        {
          label: `예측 필요 상담사 수`,
          data: predAgentData,
          backgroundColor: 'rgba(249, 115, 22, 0.7)',
        },
      ],
    };
  };
  
  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };
  
  return (
    <div className="space-y-6">
      {/* 헤더 */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">📈 예측 비교</h1>
        <p className="text-gray-600">과거 데이터와 예측 데이터를 비교합니다.</p>
      </div>
      
      {/* 조회 조건 */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">비교 조건</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* 과거 날짜 선택 */}
          <div>
            <label className="label">📊 과거 데이터 날짜</label>
            <DatePicker
              selected={historicalDate}
              onChange={(date) => setHistoricalDate(date)}
              dateFormat="yyyy-MM-dd"
              locale={ko}
              className="input-field"
              maxDate={new Date('2025-12-31')}
            />
            <p className="text-xs text-gray-500 mt-1">2022-01-01 ~ 2025-12-31</p>
          </div>
          
          {/* 예측 날짜 선택 */}
          <div>
            <label className="label">🔮 예측 데이터 날짜</label>
            <DatePicker
              selected={predictionDate}
              onChange={(date) => setPredictionDate(date)}
              dateFormat="yyyy-MM-dd"
              locale={ko}
              className="input-field"
              minDate={new Date('2026-01-01')}
            />
            <p className="text-xs text-gray-500 mt-1">2026-01-01 이후</p>
          </div>
          
          {/* 비교 버튼 */}
          <div className="flex items-end">
            <button
              onClick={handleCompare}
              disabled={loading}
              className="btn-primary w-full disabled:opacity-50"
            >
              {loading ? '비교 중...' : '📈 비교하기'}
            </button>
          </div>
        </div>
      </div>
      
      {/* 에러 메시지 */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}
      
      {/* 비교 결과 */}
      {comparisonData && (
        <>
          {/* 콜량/응대/상담사 수 비교 차트 */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">📞 콜량 · 응대 · 상담사 수 비교</h3>
            {getComparisonChartData() && (
              <Line data={getComparisonChartData()} options={chartOptions} />
            )}
          </div>
          
          {/* 평균 대기시간 비교 차트 */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">⏱️ 평균 대기시간 비교</h3>
            {getWaitTimeComparisonData() && (
              <Bar data={getWaitTimeComparisonData()} options={{
                ...chartOptions,
                scales: {
                  y: {
                    beginAtZero: true,
                    ticks: {
                      callback: function(value) {
                        return value + '초';
                      }
                    }
                  }
                }
              }} />
            )}
          </div>
          
          {/* 상담사 수 비교 차트 */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">👤 상담사 수 비교</h3>
            {getAgentComparisonData() && (
              <Bar data={getAgentComparisonData()} options={chartOptions} />
            )}
          </div>
          
          {/* 요약 통계 */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* 과거 데이터 요약 */}
            <div className="card border-l-4 border-blue-500">
              <h3 className="text-md font-semibold text-blue-800 mb-3">
                📊 과거 데이터 요약 ({comparisonData.historical?.date})
              </h3>
              <SummaryStats records={comparisonData.historical?.records || []} type="historical" />
            </div>
            
            {/* 예측 데이터 요약 */}
            <div className="card border-l-4 border-orange-500">
              <h3 className="text-md font-semibold text-orange-800 mb-3">
                🔮 예측 데이터 요약 ({comparisonData.prediction?.date})
              </h3>
              <SummaryStats records={comparisonData.prediction?.records || []} type="prediction" />
            </div>
          </div>
        </>
      )}
      
      {/* 초기 안내 */}
      {!comparisonData && !loading && (
        <div className="card text-center text-gray-500 py-12">
          <div className="text-4xl mb-4">📈</div>
          <p>과거 날짜와 예측 날짜를 선택하고 비교 버튼을 클릭하세요.</p>
        </div>
      )}
    </div>
  );
}

// 요약 통계 컴포넌트
function SummaryStats({ records, type }) {
  if (!records.length) return <p className="text-gray-500">데이터 없음</p>;
  
  const isHistorical = type === 'historical';
  
  const totalCalls = records.reduce((sum, r) => 
    sum + (isHistorical ? (r.call_count || 0) : (r.predicted_call_count || 0)), 0
  );
  
  const avgAgents = Math.round(
    records.reduce((sum, r) => 
      sum + (isHistorical ? (r.agent_count || 0) : (r.predicted_agent_count || 0)), 0
    ) / records.length
  );
  
  const avgWait = Math.round(
    records.reduce((sum, r) => 
      sum + (isHistorical ? (r.avg_wait_time || 0) : (r.predicted_avg_wait_time || 0)), 0
    ) / records.length
  );
  
  return (
    <div className="grid grid-cols-3 gap-4 text-sm">
      <div>
        <p className="text-gray-500">총 콜량</p>
        <p className="text-xl font-bold">{totalCalls.toLocaleString()}</p>
      </div>
      <div>
        <p className="text-gray-500">평균 상담사</p>
        <p className="text-xl font-bold">{avgAgents}</p>
      </div>
      <div>
        <p className="text-gray-500">평균 대기시간</p>
        <p className="text-xl font-bold">{avgWait}초</p>
      </div>
    </div>
  );
}

export default ComparePage;
