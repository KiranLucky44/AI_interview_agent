import { useState, useEffect } from 'react'
import axios from 'axios'

function InterviewReport({ sessionId, reportData: initialReportData }) {
  const [report, setReport] = useState(initialReportData)
  const [loading, setLoading] = useState(!initialReportData)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!report && sessionId) {
      fetchReport()
    }
  }, [sessionId])

  const fetchReport = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await axios.get(`http://localhost:8000/report/${sessionId}`)
      setReport(response.data)
    } catch (err) {
      setError('Failed to load report. Please try again.')
      console.error('Error fetching report:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-4"></div>
          <p className="text-gray-600">Generating your interview report...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded inline-block">
          {error}
        </div>
        <button
          onClick={fetchReport}
          className="mt-4 bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
        >
          Retry
        </button>
      </div>
    )
  }

  if (!report) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">No report data available</p>
      </div>
    )
  }

  const getScoreColor = (score) => {
    if (score >= 8) return 'text-green-600'
    if (score >= 6) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getRecommendationColor = (rec) => {
    if (rec.includes('Strong Hire') || rec.includes('Hire')) return 'text-green-600'
    if (rec.includes('Reservations')) return 'text-yellow-600'
    return 'text-red-600'
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold text-gray-800 mb-2">Interview Report</h2>
        <p className="text-gray-600">Your comprehensive evaluation</p>
      </div>

      {/* Summary */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Summary</h3>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <div className="text-sm text-gray-600">Total Questions</div>
            <div className="text-2xl font-bold text-gray-800">{report.summary?.total_questions || 0}</div>
          </div>
          <div>
            <div className="text-sm text-gray-600">Duration</div>
            <div className="text-2xl font-bold text-gray-800">
              {report.summary?.interview_duration_minutes?.toFixed(1) || 0} min
            </div>
          </div>
          <div>
            <div className="text-sm text-gray-600">Overall Score</div>
            <div className={`text-2xl font-bold ${getScoreColor(report.scores?.overall || 0)}`}>
              {report.scores?.overall?.toFixed(1) || 0}/10
            </div>
          </div>
        </div>
      </div>

      {/* Scores */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Performance Scores</h3>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="text-center">
            <div className="text-sm text-gray-600 mb-1">Technical</div>
            <div className={`text-xl font-bold ${getScoreColor(report.scores?.technical || 0)}`}>
              {report.scores?.technical?.toFixed(1) || 0}
            </div>
          </div>
          <div className="text-center">
            <div className="text-sm text-gray-600 mb-1">Communication</div>
            <div className={`text-xl font-bold ${getScoreColor(report.scores?.communication || 0)}`}>
              {report.scores?.communication?.toFixed(1) || 0}
            </div>
          </div>
          <div className="text-center">
            <div className="text-sm text-gray-600 mb-1">Completeness</div>
            <div className={`text-xl font-bold ${getScoreColor(report.scores?.completeness || 0)}`}>
              {report.scores?.completeness?.toFixed(1) || 0}
            </div>
          </div>
          <div className="text-center">
            <div className="text-sm text-gray-600 mb-1">Relevance</div>
            <div className={`text-xl font-bold ${getScoreColor(report.scores?.relevance || 0)}`}>
              {report.scores?.relevance?.toFixed(1) || 0}
            </div>
          </div>
          <div className="text-center">
            <div className="text-sm text-gray-600 mb-1">Overall</div>
            <div className={`text-xl font-bold ${getScoreColor(report.scores?.overall || 0)}`}>
              {report.scores?.overall?.toFixed(1) || 0}
            </div>
          </div>
        </div>
      </div>

      {/* Recommendation */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Recommendation</h3>
        <div className="space-y-2">
          <div className={`text-xl font-bold ${getRecommendationColor(report.recommendation?.recommendation || '')}`}>
            {report.recommendation?.recommendation || 'N/A'}
          </div>
          <div className="text-sm text-gray-600">
            Confidence: {report.recommendation?.confidence || 'N/A'}
          </div>
          <div className="text-sm text-gray-600">
            {report.recommendation?.reasoning || ''}
          </div>
        </div>
      </div>

      {/* Role Fit */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Role Fit Assessment</h3>
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-gray-700">Fit Score</span>
            <span className={`font-bold ${getScoreColor((report.role_fit?.score || 0) * 10)}`}>
              {((report.role_fit?.score || 0) * 10).toFixed(1)}/10
            </span>
          </div>
          <div className="text-gray-600">
            {report.role_fit?.assessment || 'N/A'}
          </div>
        </div>
      </div>

      {/* Strengths */}
      <div className="bg-green-50 border border-green-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Strengths</h3>
        <ul className="list-disc list-inside space-y-2">
          {report.strengths?.map((strength, idx) => (
            <li key={idx} className="text-gray-700">{strength}</li>
          ))}
        </ul>
      </div>

      {/* Weaknesses */}
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Areas for Improvement</h3>
        <ul className="list-disc list-inside space-y-2">
          {report.weaknesses?.map((weakness, idx) => (
            <li key={idx} className="text-gray-700">{weakness}</li>
          ))}
        </ul>
      </div>

      {/* Topics Covered */}
      {report.topics_covered && report.topics_covered.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Topics Covered</h3>
          <div className="flex flex-wrap gap-2">
            {report.topics_covered.map((topic, idx) => (
              <span
                key={idx}
                className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm"
              >
                {topic}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Detailed Answers */}
      {report.detailed_answers && report.detailed_answers.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Detailed Q&A</h3>
          <div className="space-y-6">
            {report.detailed_answers.map((qa, idx) => (
              <div key={idx} className="border-b border-gray-200 pb-4 last:border-b-0">
                <div className="mb-2">
                  <div className="font-semibold text-gray-800 mb-1">Q: {qa.question}</div>
                  <div className="text-gray-600 mb-2">A: {qa.answer}</div>
                  <div className="flex items-center space-x-4 text-sm">
                    <span className={`font-medium ${getScoreColor(qa.score || 0)}`}>
                      Score: {qa.score?.toFixed(1) || 0}/10
                    </span>
                    <span className="text-gray-500">
                      Quality: {qa.evaluation?.quality || 'N/A'}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default InterviewReport


