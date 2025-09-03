import React, { useState } from 'react';
import { Database, Table, ChevronDown, ChevronUp, Info } from 'lucide-react';

const DatabaseInfo = ({ databaseInfo }) => {
  const [expandedTable, setExpandedTable] = useState(null);

  if (!databaseInfo) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <Database className="w-5 h-5 text-gray-400" />
          <h3 className="text-lg font-semibold text-gray-900">
            Database Schema
          </h3>
        </div>
        <div className="flex items-center justify-center py-8">
          <div className="animate-pulse text-gray-500">Loading schema...</div>
        </div>
      </div>
    );
  }

  const toggleTable = (tableName) => {
    setExpandedTable(expandedTable === tableName ? null : tableName);
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center space-x-3 mb-6">
        <Database className="w-5 h-5 text-primary-500" />
        <h3 className="text-lg font-semibold text-gray-900">
          Database Schema
        </h3>
      </div>

      {/* Database Overview */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <div className="flex items-center space-x-2 mb-2">
          <Info className="w-4 h-4 text-gray-500" />
          <span className="text-sm font-medium text-gray-700">Overview</span>
        </div>
        <div className="space-y-1 text-sm text-gray-600">
          <div>Database: {databaseInfo.dialect}</div>
          <div>Tables: {databaseInfo.tables?.length || 0}</div>
        </div>
      </div>

      {/* Tables List */}
      <div className="space-y-3">
        <h4 className="text-md font-medium text-gray-900 flex items-center space-x-2">
          <Table className="w-4 h-4" />
          <span>Tables</span>
        </h4>

        {databaseInfo.tables?.map((tableName) => (
          <div
            key={tableName}
            className="border border-gray-200 rounded-lg overflow-hidden"
          >
            <button
              onClick={() => toggleTable(tableName)}
              className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center space-x-3">
                <Table className="w-4 h-4 text-gray-500" />
                <span className="font-medium text-gray-900">{tableName}</span>
              </div>
              {expandedTable === tableName ? (
                <ChevronUp className="w-4 h-4 text-gray-500" />
              ) : (
                <ChevronDown className="w-4 h-4 text-gray-500" />
              )}
            </button>

            {expandedTable === tableName && (
              <div className="border-t border-gray-200 p-4 bg-gray-50">
                {databaseInfo.table_info?.[tableName] ? (
                  <pre className="text-xs text-gray-700 whitespace-pre-wrap font-mono bg-white p-3 rounded border overflow-x-auto">
                    {databaseInfo.table_info[tableName]}
                  </pre>
                ) : (
                  <div className="text-sm text-gray-500">
                    No schema information available
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Schema Description */}
      <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
        <h4 className="text-sm font-medium text-blue-900 mb-2">
          About This Database
        </h4>
        <div className="text-sm text-blue-800 space-y-2">
          <p>
            This Operations Insights Database tracks enterprise workflows, audit logs, 
            routing gaps, and follow-up actions across different departments.
          </p>
          <div className="space-y-1">
            <div><strong>Department:</strong> Business departments</div>
            <div><strong>Workflow:</strong> Business processes</div>
            <div><strong>AuditLog:</strong> Historical SLA issues</div>
            <div><strong>RoutingGap:</strong> Unresolved operational issues</div>
            <div><strong>FollowUpAction:</strong> Corrective actions</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DatabaseInfo;
