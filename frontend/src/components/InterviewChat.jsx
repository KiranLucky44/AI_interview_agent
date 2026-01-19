import { useState, useEffect, useRef } from 'react'
import axios from 'axios'

function InterviewChat({ sessionId, onComplete, onReportLoaded }) {
  const [messages, setMessages] = useState([])
  const [currentAnswer, setCurrentAnswer] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [interviewStarted, setInterviewStarted] = useState(false)
  const [scores, setScores] = useState([])
  const [isComplete, setIsComplete] = useState(false)
  const messagesEndRef = useRef(null)
  const wsRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const startInterview = async () => {
    setIsLoading(true)
    try {
      const response = await axios.post('http://localhost:8000/start_interview', {
        session_id: sessionId
      })

      if (response.data.question) {
        setCurrentQuestion(response.data.question)
        setMessages([{
          role: 'interviewer',
          content: response.data.question,
          timestamp: new Date()
        }])
        setInterviewStarted(true)
      }
    } catch (err) {
      console.error('Error starting interview:', err)
      alert('Failed to start interview. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const submitAnswer = async () => {
    if (!currentAnswer.trim() || isLoading) return

    const answerText = currentAnswer.trim()
    setCurrentAnswer('')
    
    // Add user message
    const userMessage = {
      role: 'candidate',
      content: answerText,
      timestamp: new Date()
    }
    setMessages(prev => [...prev, userMessage])

    setIsLoading(true)

    try {
      const response = await axios.post('http://localhost:8000/answer', {
        session_id: sessionId,
        answer: answerText
      })

      const result = response.data

      // Add score if available
      if (result.score !== undefined) {
        setScores(prev => [...prev, result.score])
      }

      // Check if interview is complete
      if (result.interview_complete) {
        setIsComplete(true)
        setMessages(prev => [...prev, {
          role: 'system',
          content: 'Interview completed! Generating your report...',
          timestamp: new Date()
        }])
        
        // Fetch report
        setTimeout(async () => {
          try {
            const reportResponse = await axios.get(`http://localhost:8000/report/${sessionId}`)
            onReportLoaded(reportResponse.data)
            onComplete()
          } catch (err) {
            console.error('Error fetching report:', err)
          }
        }, 2000)
      } else if (result.next_question) {
        // Add next question
        setCurrentQuestion(result.next_question)
        setMessages(prev => [...prev, {
          role: 'interviewer',
          content: result.next_question,
          timestamp: new Date(),
          evaluation: result.evaluation,
          score: result.score
        }])
      }
    } catch (err) {
      console.error('Error submitting answer:', err)
      alert('Failed to submit answer. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submitAnswer()
    }
  }

  return (
    <div className="flex flex-col h-[600px]">
      <div className="mb-4">
        <h2 className="text-2xl font-semibold text-gray-800 mb-2">Interview Session</h2>
        {!interviewStarted && (
          <p className="text-gray-600">Click the button below to start your interview</p>
        )}
        {interviewStarted && !isComplete && (
          <div className="flex items-center space-x-4 text-sm text-gray-600">
            <span>Questions: {messages.filter(m => m.role === 'interviewer').length}</span>
            {scores.length > 0 && (
              <span>Avg Score: {(scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1)}/10</span>
            )}
          </div>
        )}
      </div>

      {!interviewStarted ? (
        <div className="flex-1 flex items-center justify-center">
          <button
            onClick={startInterview}
            disabled={isLoading}
            className="bg-blue-600 text-white px-8 py-4 rounded-lg font-medium text-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
          >
            {isLoading ? 'Starting...' : 'Start Interview'}
          </button>
        </div>
      ) : (
        <>
          {/* Messages */}
          <div className="flex-1 overflow-y-auto border border-gray-200 rounded-lg p-4 mb-4 bg-gray-50">
            <div className="space-y-4">
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex ${msg.role === 'candidate' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[80%] rounded-lg p-4 ${
                      msg.role === 'candidate'
                        ? 'bg-blue-600 text-white'
                        : msg.role === 'system'
                        ? 'bg-yellow-100 text-yellow-800 text-center'
                        : 'bg-white text-gray-800 border border-gray-200'
                    }`}
                  >
                    <div className="whitespace-pre-wrap">{msg.content}</div>
                    {msg.score !== undefined && (
                      <div className="mt-2 text-xs opacity-75">
                        Score: {msg.score}/10
                      </div>
                    )}
                    <div className="text-xs opacity-75 mt-1">
                      {msg.timestamp.toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-white border border-gray-200 rounded-lg p-4">
                    <div className="flex space-x-2">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </div>

          {/* Input */}
          {!isComplete && (
            <div className="flex space-x-2">
              <textarea
                value={currentAnswer}
                onChange={(e) => setCurrentAnswer(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your answer here... (Press Enter to submit)"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                rows={3}
                disabled={isLoading}
              />
              <button
                onClick={submitAnswer}
                disabled={!currentAnswer.trim() || isLoading}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                Send
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default InterviewChat


