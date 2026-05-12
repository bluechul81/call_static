import React, { useState, useEffect } from 'react';
import { format } from 'date-fns';
import { ko } from 'date-fns/locale';
import { dataApi, statisticsApi } from '../services/api';
import CallVolumeChart from '../components/CallVolumeChart';
import DataTable from '../components/DataTable';

function Dashboard() {
  const [todayData, setTodayData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const today = format(new Date(), 'yyyy-MM-dd');
  const todayDisplay = format(new Date(), 'yyyy년 M월 d일 (EEEE)', { locale: ko });
  
  useEffect(() => {
    fetchData();
  }, []);
  
  const fetchData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // 오늘 날짜 데이터 조회
      const dataResponse = await dataApi.query(today, 'daily');
      setTodayData(dataResponse.data);
      
      // 전체 요약 정보
      const summaryResponse = await statisticsApi.getSummary();
      setSummary(summaryResponse.data);
    } catch (err) {
      console.error('데이터 로드 실패:', err);
      setError('데이터를 불러오는데 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };
  
  // 현재 시간대 데이터 찾기
  const getCurrentHourData = () => {
    if (!todayData?.records?.length) return null;
    
    const currentHour = new Date().getHours();
    // 업무 시간(09:00~17:00) 범위 확인
    const adjustedHour = currentHour < 9 ? 9 : (currentHour > 17 ? 17 : currentHour);
    const hourStr = String(adjustedHour).padStart(2, '0') + '00';
    
    return todayData.records.find(r => r.hour === hourStr);
  };
  
  const currentData = getCurrentHourData();
  const isPrediction = todayData?.type === 'prediction';
  
  // 데이터 타입에 따른 필드 접근 헬퍼
  const getFieldValue = (data, historicalField, predictionField) => {
    if (!data) return null;
    return isPrediction ? data[predictionField] : data[historicalField];
  };
  
  const callCount = getFieldValue(currentData, 'call_count', 'predicted_call_count');
  const answeredCount = getFieldValue(currentData, 'answered_count', 'predicted_answered_count');
  const agentCount = getFieldValue(currentData, 'agent_count', 'predicted_agent_count');
  const avgWaitTime = getFieldValue(currentData, 'avg_wait_time', 'predicted_avg_wait_time');
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">데이터 로딩 중...</div>
      </div>
    );
  }
  
  return (
    <div className="space-y-6">
      {/* 헤더 */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">대시보드</h1>
          <p className="text-gray-600">{todayDisplay}</p>
        </div>
        <div>
          {todayData?.type && (
            <span className={todayData.type === 'historical' ? 'badge-historical' : 'badge-prediction'}>
              {todayData.type === 'historical' ? '📊 과거 데이터' : '🔮 예측 데이터'}
            </span>
          )}
        </div>
      </div>
      
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}
      
      {/* 요약 카드 */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <SummaryCard
          title={isPrediction ? "예측 콜량" : "현재 시간 콜량"}
          value={callCount != null ? callCount.toLocaleString() : '-'}
          subtitle={currentData ? `${currentData.hour.slice(0,2)}:00 ${isPrediction ? '예측' : '기준'}` : '데이터 없음'}
          icon="📞"
          color="blue"
        />
        <SummaryCard
          title={isPrediction ? "필요 상담사 수" : "현재 상담사 수"}
          value={agentCount != null ? agentCount.toLocaleString() : '-'}
          subtitle={isPrediction ? "예측 필요 인원" : "활동 중인 상담사"}
          icon="👤"
          color="green"
        />
        <SummaryCard
          title={isPrediction ? "예측 대기시간" : "평균 대기시간"}
          value={avgWaitTime != null ? `${avgWaitTime}초` : '-'}
          subtitle="고객 연결 대기시간"
          icon="⏱️"
          color="yellow"
        />
        <SummaryCard
          title="응대율"
          value={callCount > 0 
            ? `${Math.round(answeredCount / callCount * 100)}%` 
            : '-'}
          subtitle="호출 대비 응대 비율"
          icon="✅"
          color="purple"
        />
      </div>
      
      {/* 시간별 콜량 차트 */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">📈 오늘의 시간별 콜량 현황</h2>
        {todayData?.records?.length > 0 ? (
          <CallVolumeChart data={todayData.records} type={todayData.type} />
        ) : (
          <div className="text-center text-gray-500 py-8">
            데이터가 없습니다.
          </div>
        )}
      </div>
      
      {/* 데이터 테이블 */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">📋 상세 데이터</h2>
        {todayData?.records?.length > 0 ? (
          <DataTable data={todayData.records} type={todayData.type} />
        ) : (
          <div className="text-center text-gray-500 py-8">
            데이터가 없습니다.
          </div>
        )}
      </div>
      
      {/* 전체 통계 요약 */}
      {summary && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">📊 전체 데이터 현황</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-gray-500">전체 레코드:</span>
              <span className="ml-2 font-medium">{summary.total_records?.toLocaleString()}개</span>
            </div>
            <div>
              <span className="text-gray-500">데이터 기간:</span>
              <span className="ml-2 font-medium">
                {summary.date_range?.start} ~ {summary.date_range?.end}
              </span>
            </div>
            <div>
              <span className="text-gray-500">평균 콜량:</span>
              <span className="ml-2 font-medium">{summary.averages?.call_count?.toLocaleString()}건</span>
            </div>
            <div>
              <span className="text-gray-500">평균 상담사:</span>
              <span className="ml-2 font-medium">{summary.averages?.agent_count?.toLocaleString()}명</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// 요약 카드 컴포넌트
function SummaryCard({ title, value, subtitle, icon, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 border-blue-200 text-blue-600',
    green: 'bg-green-50 border-green-200 text-green-600',
    yellow: 'bg-yellow-50 border-yellow-200 text-yellow-600',
    purple: 'bg-purple-50 border-purple-200 text-purple-600',
  };
  
  return (
    <div className={`card border ${colorClasses[color]}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
          <p className="text-xs text-gray-400 mt-1">{subtitle}</p>
        </div>
        <div className="text-3xl">{icon}</div>
      </div>
    </div>
  );
}

export default Dashboard;
