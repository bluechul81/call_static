import React, { useState } from 'react';
import DatePicker from 'react-datepicker';
import { format } from 'date-fns';
import { ko } from 'date-fns/locale';
import { dataApi } from '../services/api';
import CallVolumeChart from '../components/CallVolumeChart';
import DataTable from '../components/DataTable';
import 'react-datepicker/dist/react-datepicker.css';

// 업무 시간대 목록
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

function QueryPage() {
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [queryType, setQueryType] = useState('daily');
  const [selectedHour, setSelectedHour] = useState('0900');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const handleQuery = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const dateStr = format(selectedDate, 'yyyy-MM-dd');
      const hour = queryType === 'hourly' ? selectedHour : null;
      
      const response = await dataApi.query(dateStr, queryType, hour);
      setData(response.data);
    } catch (err) {
      console.error('조회 실패:', err);
      setError('데이터 조회에 실패했습니다.');
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="space-y-6">
      {/* 헤더 */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">🔍 데이터 조회</h1>
        <p className="text-gray-600">과거 데이터 또는 미래 예측 데이터를 조회합니다.</p>
      </div>
      
      {/* 조회 조건 */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">조회 조건</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {/* 조회 유형 */}
          <div>
            <label className="label">조회 유형</label>
            <select
              value={queryType}
              onChange={(e) => setQueryType(e.target.value)}
              className="input-field"
            >
              <option value="daily">일자별 (전체 시간)</option>
              <option value="hourly">시간별 (특정 시간)</option>
            </select>
          </div>
          
          {/* 날짜 선택 */}
          <div>
            <label className="label">날짜 선택</label>
            <DatePicker
              selected={selectedDate}
              onChange={(date) => setSelectedDate(date)}
              dateFormat="yyyy-MM-dd"
              locale={ko}
              className="input-field"
              placeholderText="날짜를 선택하세요"
            />
          </div>
          
          {/* 시간 선택 (시간별 조회 시) */}
          {queryType === 'hourly' && (
            <div>
              <label className="label">시간대</label>
              <select
                value={selectedHour}
                onChange={(e) => setSelectedHour(e.target.value)}
                className="input-field"
              >
                {BUSINESS_HOURS.map((hour) => (
                  <option key={hour.value} value={hour.value}>
                    {hour.label}
                  </option>
                ))}
              </select>
            </div>
          )}
          
          {/* 조회 버튼 */}
          <div className="flex items-end">
            <button
              onClick={handleQuery}
              disabled={loading}
              className="btn-primary w-full disabled:opacity-50"
            >
              {loading ? '조회 중...' : '🔍 조회'}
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
      
      {/* 조회 결과 */}
      {data && (
        <>
          {/* 결과 헤더 */}
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold text-gray-900">
                📋 조회 결과: {data.date}
              </h2>
              <p className="text-sm text-gray-500">
                {data.records?.length || 0}개의 레코드
              </p>
            </div>
            <span className={data.type === 'historical' ? 'badge-historical' : 'badge-prediction'}>
              {data.type === 'historical' ? '📊 과거 데이터' : '🔮 예측 데이터'}
            </span>
          </div>
          
          {/* 차트 */}
          {data.records?.length > 0 && (
            <div className="card">
              <h3 className="text-md font-semibold text-gray-900 mb-4">📈 시각화</h3>
              <CallVolumeChart data={data.records} type={data.type} />
            </div>
          )}
          
          {/* 테이블 */}
          <div className="card">
            <h3 className="text-md font-semibold text-gray-900 mb-4">📋 상세 데이터</h3>
            {data.records?.length > 0 ? (
              <DataTable data={data.records} type={data.type} />
            ) : (
              <div className="text-center text-gray-500 py-8">
                해당 조건의 데이터가 없습니다.
              </div>
            )}
          </div>
        </>
      )}
      
      {/* 초기 안내 메시지 */}
      {!data && !loading && (
        <div className="card text-center text-gray-500 py-12">
          <div className="text-4xl mb-4">🔍</div>
          <p>조회 조건을 설정하고 조회 버튼을 클릭하세요.</p>
          <p className="text-sm mt-2">
            • 2025-12-31 이전: 과거 데이터 (DB 조회)<br />
            • 2026-01-01 이후: 예측 데이터 (ML 모델)
          </p>
        </div>
      )}
    </div>
  );
}

export default QueryPage;
