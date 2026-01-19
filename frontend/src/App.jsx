import { useState } from 'react'
import ResumeUpload from './components/ResumeUpload'
import JobDescriptionInput from './components/JobDescriptionInput'
import InterviewChat from './components/InterviewChat'
import InterviewReport from './components/InterviewReport'
import './App.css'

function App() {
  const [step, setStep] = useState('upload') // upload, jd, interview, report
  const [sessionId, setSessionId] = useState(null)
  const [resumeUploaded, setResumeUploaded] = useState(false)
  const [jdUploaded, setJdUploaded] = useState(false)
  const [interviewComplete, setInterviewComplete] = useState(false)
  const [reportData, setReportData] = useState(null)

  const handleResumeUploaded = (id) => {
    setSessionId(id)
    setResumeUploaded(true)
    setStep('jd')
  }

  const handleJDUploaded = () => {
    setJdUploaded(true)
    setStep('interview')
  }

  const handleInterviewComplete = () => {
    setInterviewComplete(true)
    setStep('report')
  }

  const handleReportLoaded = (data) => {
    setReportData(data)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            AI Interview Agent
          </h1>
          <p className="text-gray-600">
            Personalized, adaptive interview simulation powered by AI
          </p>
        </header>

        <div className="max-w-4xl mx-auto">
          {/* Progress Indicator */}
          <div className="mb-8">
            <div className="flex items-center justify-center space-x-4">
              <div className={`flex items-center ${step === 'upload' ? 'text-blue-600' : resumeUploaded ? 'text-green-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === 'upload' ? 'bg-blue-600 text-white' : resumeUploaded ? 'bg-green-600 text-white' : 'bg-gray-300'}`}>
                  {resumeUploaded ? '✓' : '1'}
                </div>
                <span className="ml-2 font-medium">Resume</span>
              </div>
              <div className={`w-16 h-1 ${jdUploaded ? 'bg-green-600' : 'bg-gray-300'}`}></div>
              <div className={`flex items-center ${step === 'jd' ? 'text-blue-600' : jdUploaded ? 'text-green-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === 'jd' ? 'bg-blue-600 text-white' : jdUploaded ? 'bg-green-600 text-white' : 'bg-gray-300'}`}>
                  {jdUploaded ? '✓' : '2'}
                </div>
                <span className="ml-2 font-medium">Job Description</span>
              </div>
              <div className={`w-16 h-1 ${interviewComplete ? 'bg-green-600' : 'bg-gray-300'}`}></div>
              <div className={`flex items-center ${step === 'interview' ? 'text-blue-600' : interviewComplete ? 'text-green-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === 'interview' ? 'bg-blue-600 text-white' : interviewComplete ? 'bg-green-600 text-white' : 'bg-gray-300'}`}>
                  {interviewComplete ? '✓' : '3'}
                </div>
                <span className="ml-2 font-medium">Interview</span>
              </div>
              <div className={`w-16 h-1 ${step === 'report' ? 'bg-blue-600' : 'bg-gray-300'}`}></div>
              <div className={`flex items-center ${step === 'report' ? 'text-blue-600' : 'text-gray-400'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === 'report' ? 'bg-blue-600 text-white' : 'bg-gray-300'}`}>
                  4
                </div>
                <span className="ml-2 font-medium">Report</span>
              </div>
            </div>
          </div>

          {/* Step Content */}
          <div className="bg-white rounded-lg shadow-xl p-6">
            {step === 'upload' && (
              <ResumeUpload onUploaded={handleResumeUploaded} />
            )}
            {step === 'jd' && sessionId && (
              <JobDescriptionInput 
                sessionId={sessionId}
                onUploaded={handleJDUploaded}
              />
            )}
            {step === 'interview' && sessionId && (
              <InterviewChat 
                sessionId={sessionId}
                onComplete={handleInterviewComplete}
                onReportLoaded={handleReportLoaded}
              />
            )}
            {step === 'report' && sessionId && (
              <InterviewReport 
                sessionId={sessionId}
                reportData={reportData}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default App


