import React, { useState } from 'react';
import { CheckCircle, XCircle, Clock, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

const ResultsDisplay = ({ results, loading, error, queryHistory }) => {
  const [showHistory, setShowHistory] = useState(false);
  const [expandedHistoryItem, setExpandedHistoryItem] = useState(null);

  const LoadingAnimation = () => (
    <div className="flex items-center justify-center py-12">
      <div className="loading-dots">
        <div></div>
        <div></div>
        <div></div>
        <div></div>
      </div>
    </div>
  );

  const formatTimestamp = (timestamp) => {
    return new Date().toLocaleString();
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <Clock className="w-5 h-5 text-primary-500 animate-pulse" />
          <h3 className="text-lg font-semibold text-gray-900">
            Processing Your Query...
          </h3>
        </div>
        <LoadingAnimation />
        <div className="text-center text-gray-500 text-sm">
          Our AI is analyzing your question and generating SQL queries
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-red-200 p-6">
        <div className="flex items-center space-x-3 mb-4">
          <XCircle className="w-5 h-5 text-red-500" />
          <h3 className="text-lg font-semibold text-red-900">
            Error Processing Query
          </h3>
        </div>
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-700">{error}</p>
        </div>
        <div className="mt-4 text-sm text-gray-600">
          <p>Please try:</p>
          <ul className="list-disc list-inside mt-2 space-y-1">
            <li>Rephrasing your question</li>
            <li>Using one of the example queries</li>
            <li>Checking if the service is running properly</li>
          </ul>
        </div>
      </div>
    );
  }

  if (!results && !queryHistory.length) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="text-center py-12">
          <AlertTriangle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            No Results Yet
          </h3>
          <p className="text-gray-600">
            Ask a question about your operational data to see insights here.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Current Results */}
      {results && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center space-x-3 mb-6">
            <CheckCircle className="w-5 h-5 text-green-500" />
            <h3 className="text-lg font-semibold text-gray-900">
              Query Results
            </h3>
            <span className="text-sm text-gray-500">
              {formatTimestamp()}
            </span>
          </div>

          <div className="space-y-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-sm font-medium text-gray-700 mb-2">
                Question:
              </div>
              <div className="text-gray-900">{results.question}</div>
            </div>

            <div className="border-t pt-4">
              <div className="text-sm font-medium text-gray-700 mb-3">
                Answer:
              </div>
              <div className="prose prose-sm max-w-none">
                <ReactMarkdown 
                  className="text-gray-900 leading-relaxed"
                  components={{
                    p: ({ children }) => <p className="mb-3">{children}</p>,
                    ul: ({ children }) => <ul className="list-disc list-inside mb-3 space-y-1">{children}</ul>,
                    ol: ({ children }) => <ol className="list-decimal list-inside mb-3 space-y-1">{children}</ol>,
                    li: ({ children }) => <li className="text-gray-700">{children}</li>,
                    strong: ({ children }) => <strong className="font-semibold text-gray-900">{children}</strong>,
                  }}
                >
                  {results.answer}
                </ReactMarkdown>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Query History */}
      {queryHistory.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <button
            onClick={() => setShowHistory(!showHistory)}
            className="flex items-center justify-between w-full text-left"
          >
            <h3 className="text-lg font-semibold text-gray-900">
              Query History ({queryHistory.length})
            </h3>
            {showHistory ? (
              <ChevronUp className="w-5 h-5 text-gray-500" />
            ) : (
              <ChevronDown className="w-5 h-5 text-gray-500" />
            )}
          </button>

          {showHistory && (
            <div className="mt-4 space-y-3">
              {queryHistory.map((item, index) => (
                <div
                  key={index}
                  className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors"
                >
                  <button
                    onClick={() => setExpandedHistoryItem(
                      expandedHistoryItem === index ? null : index
                    )}
                    className="flex items-center justify-between w-full text-left"
                  >
                    <div className="text-sm font-medium text-gray-900">
                      {item.question}
                    </div>
                    {expandedHistoryItem === index ? (
                      <ChevronUp className="w-4 h-4 text-gray-500 flex-shrink-0 ml-2" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-gray-500 flex-shrink-0 ml-2" />
                    )}
                  </button>

                  {expandedHistoryItem === index && (
                    <div className="mt-3 pt-3 border-t border-gray-200">
                      <div className="prose prose-sm max-w-none">
                        <ReactMarkdown 
                          className="text-gray-700 text-sm"
                          components={{
                            p: ({ children }) => <p className="mb-2">{children}</p>,
                            ul: ({ children }) => <ul className="list-disc list-inside mb-2 space-y-1">{children}</ul>,
                            li: ({ children }) => <li className="text-gray-600">{children}</li>,
                          }}
                        >
                          {item.answer}
                        </ReactMarkdown>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ResultsDisplay;
