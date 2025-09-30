'use client'

import { motion } from 'framer-motion'
import { 
  ChartBarIcon, 
  FaceSmileIcon, 
  UsersIcon,
  TrophyIcon,
  ClockIcon,
  SparklesIcon,
  HeartIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline'

interface AdvancedAnalyticsProps {
  analytics: {
    meeting_efficiency: {
      overall_score: number
      components: {
        decision_making: number
        action_orientation: number
        content_quality: number
        time_management: number
        focus_level: number
        productivity: number
      }
      metrics: {
        total_statements: number
        decisions_per_hour: number
        actions_per_hour: number
        avg_statement_length: number
        participation_balance: number
      }
      recommendations: string[]
    }
    sentiment_analysis: {
      overall_sentiment: number
      sentiment_stability: number
      distribution: {
        positive: number
        negative: number
        neutral: number
        positive_percentage: number
        negative_percentage: number
      }
      speaker_sentiments: Record<string, {
        avg_sentiment: number
        statement_count: number
        sentiment_range: number
      }>
      sentiment_trend: 'improving' | 'declining' | 'stable'
      emotional_indicators: {
        excitement: number
        concern: number
        agreement: number
      }
    }
    team_performance: {
      team_size: number
      total_participation: number
      collaboration_score: number
      individual_performance: Record<string, {
        participation_rate: number
        statement_count: number
        avg_words_per_statement: number
        questions_asked: number
        solutions_provided: number
        actions_assigned: number
        decisions_made: number
        performance_score: number
        performance_components: {
          participation: number
          engagement: number
          contribution: number
          responsibility: number
          decision_making: number
        }
      }>
      team_balance: number
      leadership_indicators: Record<string, {
        performance_score: number
        leadership_traits: string[]
      }>
      recommendations: string[]
    }
  }
}

export default function AdvancedAnalytics({ analytics }: AdvancedAnalyticsProps) {
  const { meeting_efficiency, sentiment_analysis, team_performance } = analytics

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 bg-green-100'
    if (score >= 60) return 'text-yellow-600 bg-yellow-100'
    return 'text-red-600 bg-red-100'
  }

  const getScoreColorBorder = (score: number) => {
    if (score >= 80) return 'border-green-200'
    if (score >= 60) return 'border-yellow-200'
    return 'border-red-200'
  }

  const getSentimentEmoji = (sentiment: number) => {
    if (sentiment > 0.2) return '😊'
    if (sentiment > 0) return '🙂'
    if (sentiment > -0.2) return '😐'
    return '😟'
  }

  const getSentimentTrendIcon = (trend: string) => {
    switch (trend) {
      case 'improving': return '📈'
      case 'declining': return '📉'
      default: return '📊'
    }
  }

  return (
    <div className="space-y-8">
      {/* Meeting Efficiency */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6"
      >
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-blue-100 rounded-xl">
            <ChartBarIcon className="h-6 w-6 text-blue-600" />
          </div>
          <div>
            <h3 className="text-xl font-semibold text-gray-900">Meeting Efficiency Score</h3>
            <p className="text-gray-600">How productive and effective was this meeting?</p>
          </div>
        </div>

        {/* Overall Score */}
        <div className="mb-8">
          <div className="flex items-center gap-4 mb-4">
            <div className={`text-4xl font-bold px-6 py-3 rounded-2xl ${getScoreColor(meeting_efficiency.overall_score)}`}>
              {meeting_efficiency.overall_score}%
            </div>
            <div>
              <div className="text-lg font-medium text-gray-900">Overall Efficiency</div>
              <div className="text-sm text-gray-600">
                {meeting_efficiency.overall_score >= 80 ? 'Excellent meeting!' : 
                 meeting_efficiency.overall_score >= 60 ? 'Good meeting with room for improvement' : 
                 'Meeting could be more efficient'}
              </div>
            </div>
          </div>
        </div>

        {/* Components Breakdown */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
          {Object.entries(meeting_efficiency.components).map(([key, value]) => (
            <div key={key} className={`p-4 rounded-xl border-2 ${getScoreColorBorder(value)}`}>
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm font-medium text-gray-700 capitalize">
                  {key.replace('_', ' ')}
                </span>
                <span className={`text-lg font-bold ${getScoreColor(value)} px-2 py-1 rounded-lg`}>
                  {Math.round(value)}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    value >= 80 ? 'bg-green-500' : 
                    value >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                  }`}
                  style={{ width: `${value}%` }}
                />
              </div>
            </div>
          ))}
        </div>

        {/* Key Metrics */}
        <div className="bg-gray-50 rounded-xl p-4 mb-6">
          <h4 className="font-medium text-gray-900 mb-3">Key Metrics</h4>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{meeting_efficiency.metrics.total_statements}</div>
              <div className="text-gray-600">Statements</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{meeting_efficiency.metrics.decisions_per_hour}</div>
              <div className="text-gray-600">Decisions/Hour</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">{meeting_efficiency.metrics.actions_per_hour}</div>
              <div className="text-gray-600">Actions/Hour</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-orange-600">{meeting_efficiency.metrics.avg_statement_length}</div>
              <div className="text-gray-600">Avg Words</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-indigo-600">{Math.round(meeting_efficiency.metrics.participation_balance)}%</div>
              <div className="text-gray-600">Balance</div>
            </div>
          </div>
        </div>

        {/* Recommendations */}
        {meeting_efficiency.recommendations.length > 0 && (
          <div className="bg-blue-50 rounded-xl p-4">
            <h4 className="font-medium text-blue-900 mb-3 flex items-center gap-2">
              <SparklesIcon className="h-5 w-5" />
              Recommendations for Better Meetings
            </h4>
            <ul className="space-y-2">
              {meeting_efficiency.recommendations.map((rec, idx) => (
                <li key={idx} className="text-sm text-blue-800 flex items-start gap-2">
                  <CheckCircleIcon className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        )}
      </motion.div>

      {/* Sentiment Analysis */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6"
      >
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-pink-100 rounded-xl">
            <HeartIcon className="h-6 w-6 text-pink-600" />
          </div>
          <div>
            <h3 className="text-xl font-semibold text-gray-900">Sentiment Analysis</h3>
            <p className="text-gray-600">Emotional tone and mood throughout the meeting</p>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Overall Sentiment */}
          <div className="space-y-4">
            <div className="text-center p-6 bg-gradient-to-br from-pink-50 to-purple-50 rounded-xl">
              <div className="text-6xl mb-2">{getSentimentEmoji(sentiment_analysis.overall_sentiment)}</div>
              <div className="text-2xl font-bold text-gray-900">
                {sentiment_analysis.overall_sentiment > 0 ? 'Positive' : 
                 sentiment_analysis.overall_sentiment < 0 ? 'Negative' : 'Neutral'}
              </div>
              <div className="text-lg text-gray-600">
                Score: {sentiment_analysis.overall_sentiment.toFixed(2)}
              </div>
              <div className="text-sm text-gray-500 mt-2">
                Stability: {Math.round(sentiment_analysis.sentiment_stability * 100)}%
              </div>
            </div>

            {/* Sentiment Trend */}
            <div className="p-4 bg-gray-50 rounded-xl">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-2xl">{getSentimentTrendIcon(sentiment_analysis.sentiment_trend)}</span>
                <span className="font-medium text-gray-900">
                  Sentiment Trend: {sentiment_analysis.sentiment_trend.charAt(0).toUpperCase() + sentiment_analysis.sentiment_trend.slice(1)}
                </span>
              </div>
              <div className="text-sm text-gray-600">
                {sentiment_analysis.sentiment_trend === 'improving' ? 'Meeting mood improved over time' :
                 sentiment_analysis.sentiment_trend === 'declining' ? 'Meeting mood declined over time' :
                 'Meeting mood remained stable throughout'}
              </div>
            </div>
          </div>

          {/* Sentiment Distribution */}
          <div className="space-y-4">
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Sentiment Distribution</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">😊 Positive</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="h-2 bg-green-500 rounded-full"
                        style={{ width: `${sentiment_analysis.distribution.positive_percentage}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium text-gray-900 w-12">
                      {sentiment_analysis.distribution.positive_percentage}%
                    </span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">😐 Neutral</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="h-2 bg-gray-500 rounded-full"
                        style={{ width: `${100 - sentiment_analysis.distribution.positive_percentage - sentiment_analysis.distribution.negative_percentage}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium text-gray-900 w-12">
                      {Math.round(100 - sentiment_analysis.distribution.positive_percentage - sentiment_analysis.distribution.negative_percentage)}%
                    </span>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">😟 Negative</span>
                  <div className="flex items-center gap-2">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="h-2 bg-red-500 rounded-full"
                        style={{ width: `${sentiment_analysis.distribution.negative_percentage}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium text-gray-900 w-12">
                      {sentiment_analysis.distribution.negative_percentage}%
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Emotional Indicators */}
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Emotional Indicators</h4>
              <div className="grid grid-cols-3 gap-3">
                <div className="text-center p-3 bg-yellow-50 rounded-lg">
                  <div className="text-2xl mb-1">🎉</div>
                  <div className="text-lg font-bold text-yellow-700">{sentiment_analysis.emotional_indicators.excitement}</div>
                  <div className="text-xs text-yellow-600">Excitement</div>
                </div>
                <div className="text-center p-3 bg-red-50 rounded-lg">
                  <div className="text-2xl mb-1">⚠️</div>
                  <div className="text-lg font-bold text-red-700">{sentiment_analysis.emotional_indicators.concern}</div>
                  <div className="text-xs text-red-600">Concern</div>
                </div>
                <div className="text-center p-3 bg-green-50 rounded-lg">
                  <div className="text-2xl mb-1">🤝</div>
                  <div className="text-lg font-bold text-green-700">{sentiment_analysis.emotional_indicators.agreement}</div>
                  <div className="text-xs text-green-600">Agreement</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Team Performance */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6"
      >
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-purple-100 rounded-xl">
            <UsersIcon className="h-6 w-6 text-purple-600" />
          </div>
          <div>
            <h3 className="text-xl font-semibold text-gray-900">Team Performance</h3>
            <p className="text-gray-600">Individual contributions and collaboration metrics</p>
          </div>
        </div>

        {/* Team Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="text-center p-4 bg-blue-50 rounded-xl">
            <div className="text-2xl font-bold text-blue-600">{team_performance.team_size}</div>
            <div className="text-sm text-blue-700">Team Members</div>
          </div>
          <div className="text-center p-4 bg-green-50 rounded-xl">
            <div className="text-2xl font-bold text-green-600">{Math.round(team_performance.collaboration_score)}%</div>
            <div className="text-sm text-green-700">Collaboration</div>
          </div>
          <div className="text-center p-4 bg-purple-50 rounded-xl">
            <div className="text-2xl font-bold text-purple-600">{Math.round(team_performance.team_balance)}%</div>
            <div className="text-sm text-purple-700">Balance</div>
          </div>
          <div className="text-center p-4 bg-orange-50 rounded-xl">
            <div className="text-2xl font-bold text-orange-600">{team_performance.total_participation}</div>
            <div className="text-sm text-orange-700">Total Statements</div>
          </div>
        </div>

        {/* Individual Performance */}
        <div className="space-y-4">
          <h4 className="font-medium text-gray-900">Individual Performance</h4>
          <div className="space-y-3">
            {Object.entries(team_performance.individual_performance)
              .sort(([,a], [,b]) => b.performance_score - a.performance_score)
              .map(([speaker, performance]) => (
              <div key={speaker} className="p-4 bg-gray-50 rounded-xl">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                      <span className="text-white font-medium text-sm">
                        {speaker.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()}
                      </span>
                    </div>
                    <div>
                      <div className="font-medium text-gray-900">{speaker}</div>
                      <div className="text-sm text-gray-600">
                        {performance.statement_count} statements • {performance.participation_rate}% participation
                      </div>
                    </div>
                    {/* Leadership Badge */}
                    {team_performance.leadership_indicators[speaker] && (
                      <div className="flex items-center gap-1 px-2 py-1 bg-yellow-100 rounded-full">
                        <TrophyIcon className="h-4 w-4 text-yellow-600" />
                        <span className="text-xs font-medium text-yellow-700">Leader</span>
                      </div>
                    )}
                  </div>
                  <div className={`text-xl font-bold px-3 py-1 rounded-lg ${getScoreColor(performance.performance_score)}`}>
                    {Math.round(performance.performance_score)}%
                  </div>
                </div>
                
                {/* Performance Components */}
                <div className="grid grid-cols-2 md:grid-cols-5 gap-2 text-xs">
                  {Object.entries(performance.performance_components).map(([component, score]) => (
                    <div key={component} className="text-center">
                      <div className="w-full bg-gray-200 rounded-full h-1.5 mb-1">
                        <div
                          className={`h-1.5 rounded-full ${
                            score >= 80 ? 'bg-green-500' : 
                            score >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                          }`}
                          style={{ width: `${score}%` }}
                        />
                      </div>
                      <div className="text-gray-600 capitalize">{component.replace('_', ' ')}</div>
                      <div className="font-medium">{Math.round(score)}%</div>
                    </div>
                  ))}
                </div>

                {/* Activity Stats */}
                <div className="flex gap-4 mt-3 text-sm text-gray-600">
                  <span>❓ {performance.questions_asked} questions</span>
                  <span>💡 {performance.solutions_provided} solutions</span>
                  <span>✅ {performance.actions_assigned} actions</span>
                  <span>🎯 {performance.decisions_made} decisions</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Team Recommendations */}
        {team_performance.recommendations.length > 0 && (
          <div className="mt-6 bg-purple-50 rounded-xl p-4">
            <h4 className="font-medium text-purple-900 mb-3 flex items-center gap-2">
              <SparklesIcon className="h-5 w-5" />
              Team Improvement Recommendations
            </h4>
            <ul className="space-y-2">
              {team_performance.recommendations.map((rec, idx) => (
                <li key={idx} className="text-sm text-purple-800 flex items-start gap-2">
                  <CheckCircleIcon className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        )}
      </motion.div>
    </div>
  )
}
