import React from 'react';

function DataTable({ data, type }) {
  const isHistorical = type === 'historical';
  
  // 테이블 컬럼 정의
  const columns = isHistorical
    ? [
        { key: 'hour', label: '시간', format: (v) => `${v?.slice(0, 2)}:00` },
        { key: 'agent_count', label: '상담사 수', format: (v) => v?.toLocaleString() },
        { key: 'call_count', label: '호출 건수', format: (v) => v?.toLocaleString() },
        { key: 'answered_count', label: '응대 건수', format: (v) => v?.toLocaleString() },
        { key: 'missed_count', label: '미연결', format: (v) => v?.toLocaleString() },
        { key: 'avg_wait_time', label: '평균 대기(초)', format: (v) => v?.toLocaleString() },
        { key: 'answer_rate', label: '응대율', format: (v, row) => {
          if (!row.call_count) return '-';
          const rate = (row.answered_count / row.call_count * 100).toFixed(1);
          return `${rate}%`;
        }},
      ]
    : [
        { key: 'hour', label: '시간', format: (v) => `${v?.slice(0, 2)}:00` },
        { key: 'predicted_agent_count', label: '필요 상담사', format: (v) => v?.toLocaleString() },
        { key: 'predicted_call_count', label: '예측 호출', format: (v) => v?.toLocaleString() },
        { key: 'predicted_answered_count', label: '예측 응대', format: (v) => v?.toLocaleString() },
        { key: 'predicted_avg_wait_time', label: '예측 대기(초)', format: (v) => v?.toLocaleString() },
      ];
  
  if (!data || data.length === 0) {
    return (
      <div className="text-center text-gray-500 py-8">
        데이터가 없습니다.
      </div>
    );
  }
  
  return (
    <div className="overflow-x-auto">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col.key}>{col.label}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {data.map((row, index) => (
            <tr key={index}>
              {columns.map((col) => (
                <td key={col.key}>
                  {col.format ? col.format(row[col.key], row) : row[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
        {/* 합계 행 */}
        <tfoot className="bg-gray-50 font-medium">
          <tr>
            <td className="px-4 py-3 text-sm">합계/평균</td>
            {columns.slice(1).map((col) => {
              if (col.key === 'answer_rate') {
                const totalCalls = data.reduce((s, r) => s + (r.call_count || 0), 0);
                const totalAnswered = data.reduce((s, r) => s + (r.answered_count || 0), 0);
                const rate = totalCalls ? (totalAnswered / totalCalls * 100).toFixed(1) : 0;
                return <td key={col.key} className="px-4 py-3 text-sm">{rate}%</td>;
              }
              
              const isAvg = col.key.includes('avg') || col.key.includes('rate');
              const value = isAvg
                ? Math.round(data.reduce((s, r) => s + (r[col.key] || 0), 0) / data.length)
                : data.reduce((s, r) => s + (r[col.key] || 0), 0);
              
              return (
                <td key={col.key} className="px-4 py-3 text-sm">
                  {value?.toLocaleString()}
                </td>
              );
            })}
          </tr>
        </tfoot>
      </table>
    </div>
  );
}

export default DataTable;
