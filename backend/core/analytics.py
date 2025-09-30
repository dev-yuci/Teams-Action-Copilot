#!/usr/bin/env python3
"""
Advanced Analytics Module for Teams Action Copilot
Provides meeting efficiency, sentiment analysis, and team performance metrics
"""
import re
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
import statistics
from collections import defaultdict, Counter

class MeetingAnalytics:
    """Advanced analytics for meeting transcripts"""
    
    def __init__(self):
        # Positive sentiment indicators
        self.positive_words = {
            'en': ['great', 'excellent', 'good', 'perfect', 'amazing', 'fantastic', 'wonderful', 
                   'outstanding', 'brilliant', 'awesome', 'love', 'like', 'agree', 'yes', 'absolutely',
                   'definitely', 'certainly', 'exactly', 'right', 'correct', 'perfect', 'success',
                   'achieved', 'completed', 'done', 'finished', 'resolved', 'solved'],
            'tr': ['harika', 'mükemmel', 'güzel', 'iyi', 'muhteşem', 'fantastik', 'olağanüstü',
                   'başarılı', 'tamamlandı', 'bitti', 'çözüldü', 'evet', 'kesinlikle', 'tabii',
                   'doğru', 'katılıyorum', 'onaylıyorum', 'seviyorum', 'beğeniyorum', 'başardık']
        }
        
        # Negative sentiment indicators
        self.negative_words = {
            'en': ['bad', 'terrible', 'awful', 'horrible', 'disappointing', 'failed', 'problem',
                   'issue', 'concern', 'worry', 'difficult', 'hard', 'impossible', 'can\'t', 'won\'t',
                   'disagree', 'no', 'never', 'wrong', 'incorrect', 'mistake', 'error', 'delay',
                   'late', 'behind', 'stuck', 'blocked', 'frustrated', 'angry', 'upset'],
            'tr': ['kötü', 'berbat', 'korkunç', 'başarısız', 'problem', 'sorun', 'endişe', 'zor',
                   'imkansız', 'yapamam', 'yapmayacağım', 'katılmıyorum', 'hayır', 'asla', 'yanlış',
                   'hata', 'gecikme', 'geç', 'geride', 'takıldık', 'engellenmiş', 'sinirli', 'üzgün']
        }
        
        # Efficiency indicators
        self.efficiency_indicators = {
            'positive': ['decided', 'agreed', 'resolved', 'completed', 'action', 'next step', 'deadline',
                        'assign', 'responsible', 'commit', 'will do', 'karar', 'anlaştık', 'çözüldü',
                        'tamamlandı', 'eylem', 'sonraki adım', 'son tarih', 'atama', 'sorumlu', 'yapacağım'],
            'negative': ['confused', 'unclear', 'don\'t understand', 'repeat', 'what', 'huh', 'sorry',
                        'can you clarify', 'I missed', 'karışık', 'belirsiz', 'anlamadım', 'tekrar',
                        'ne', 'özür', 'açıklayabilir misin', 'kaçırdım']
        }

    def calculate_meeting_efficiency(self, items: List[Dict], decisions: List[Dict], actions: List[Dict]) -> Dict:
        """Calculate comprehensive meeting efficiency score"""
        
        if not items:
            return self._empty_efficiency_score()
        
        # Basic metrics
        total_statements = len(items)
        decision_count = len(decisions)
        action_count = len(actions)
        
        # Time analysis
        time_metrics = self._analyze_meeting_time(items)
        
        # Content analysis
        content_metrics = self._analyze_content_quality(items)
        
        # Productivity indicators
        productivity_score = self._calculate_productivity_score(items, decisions, actions)
        
        # Focus and clarity metrics
        focus_score = self._calculate_focus_score(items)
        
        # Overall efficiency calculation
        efficiency_components = {
            'decision_making': min(100, (decision_count / max(1, total_statements / 20)) * 100),
            'action_orientation': min(100, (action_count / max(1, total_statements / 15)) * 100),
            'content_quality': content_metrics['quality_score'],
            'time_management': time_metrics['efficiency_score'],
            'focus_level': focus_score,
            'productivity': productivity_score
        }
        
        # Weighted average for overall score
        weights = {
            'decision_making': 0.25,
            'action_orientation': 0.25,
            'content_quality': 0.20,
            'time_management': 0.15,
            'focus_level': 0.10,
            'productivity': 0.05
        }
        
        overall_score = sum(efficiency_components[key] * weights[key] for key in weights)
        
        return {
            'overall_score': round(overall_score, 1),
            'components': efficiency_components,
            'metrics': {
                'total_statements': total_statements,
                'decisions_per_hour': round((decision_count / max(0.1, time_metrics['duration_hours'])), 1),
                'actions_per_hour': round((action_count / max(0.1, time_metrics['duration_hours'])), 1),
                'avg_statement_length': content_metrics['avg_length'],
                'participation_balance': content_metrics['participation_balance']
            },
            'recommendations': self._generate_efficiency_recommendations(efficiency_components)
        }

    def analyze_sentiment(self, items: List[Dict]) -> Dict:
        """Analyze overall meeting sentiment and emotional tone"""
        
        if not items:
            return self._empty_sentiment_analysis()
        
        sentiment_scores = []
        speaker_sentiments = defaultdict(list)
        timeline_sentiments = []
        
        for item in items:
            text = item.get('text', '').lower()
            speaker = item.get('speaker', 'Unknown')
            timestamp = item.get('ts', '')
            
            # Calculate sentiment for this statement
            sentiment = self._calculate_statement_sentiment(text)
            sentiment_scores.append(sentiment)
            speaker_sentiments[speaker].append(sentiment)
            
            # Timeline analysis
            timeline_sentiments.append({
                'timestamp': timestamp,
                'sentiment': sentiment,
                'speaker': speaker
            })
        
        # Overall sentiment metrics
        avg_sentiment = statistics.mean(sentiment_scores) if sentiment_scores else 0
        sentiment_std = statistics.stdev(sentiment_scores) if len(sentiment_scores) > 1 else 0
        
        # Sentiment distribution
        positive_count = sum(1 for s in sentiment_scores if s > 0.1)
        negative_count = sum(1 for s in sentiment_scores if s < -0.1)
        neutral_count = len(sentiment_scores) - positive_count - negative_count
        
        # Speaker sentiment analysis
        speaker_analysis = {}
        for speaker, scores in speaker_sentiments.items():
            if scores:
                speaker_analysis[speaker] = {
                    'avg_sentiment': round(statistics.mean(scores), 2),
                    'statement_count': len(scores),
                    'sentiment_range': round(max(scores) - min(scores), 2) if len(scores) > 1 else 0
                }
        
        return {
            'overall_sentiment': round(avg_sentiment, 2),
            'sentiment_stability': round(1 / (1 + sentiment_std), 2),  # Higher = more stable
            'distribution': {
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count,
                'positive_percentage': round((positive_count / len(sentiment_scores)) * 100, 1),
                'negative_percentage': round((negative_count / len(sentiment_scores)) * 100, 1)
            },
            'speaker_sentiments': speaker_analysis,
            'sentiment_trend': self._analyze_sentiment_trend(timeline_sentiments),
            'emotional_indicators': self._detect_emotional_indicators(items)
        }

    def analyze_team_performance(self, items: List[Dict], decisions: List[Dict], actions: List[Dict]) -> Dict:
        """Analyze team collaboration and individual performance metrics"""
        
        if not items:
            return self._empty_team_analysis()
        
        # Speaker participation analysis
        speaker_stats = defaultdict(lambda: {
            'statement_count': 0,
            'total_words': 0,
            'decisions_made': 0,
            'actions_assigned': 0,
            'questions_asked': 0,
            'solutions_provided': 0
        })
        
        # Analyze each statement
        for item in items:
            speaker = item.get('speaker', 'Unknown')
            text = item.get('text', '')
            
            speaker_stats[speaker]['statement_count'] += 1
            speaker_stats[speaker]['total_words'] += len(text.split())
            
            # Question detection
            if '?' in text or any(q in text.lower() for q in ['how', 'what', 'when', 'where', 'why', 'nasıl', 'ne', 'neden']):
                speaker_stats[speaker]['questions_asked'] += 1
            
            # Solution indicators
            if any(sol in text.lower() for sol in ['solution', 'suggest', 'recommend', 'propose', 'çözüm', 'öner']):
                speaker_stats[speaker]['solutions_provided'] += 1
        
        # Analyze decisions and actions by speaker
        for decision in decisions:
            speaker = decision.get('speaker', 'Unknown')
            if speaker in speaker_stats:
                speaker_stats[speaker]['decisions_made'] += 1
        
        for action in actions:
            owner = action.get('owner', '')
            if owner and owner in speaker_stats:
                speaker_stats[owner]['actions_assigned'] += 1
        
        # Calculate performance metrics
        total_statements = sum(stats['statement_count'] for stats in speaker_stats.values())
        total_words = sum(stats['total_words'] for stats in speaker_stats.values())
        
        team_metrics = {}
        for speaker, stats in speaker_stats.items():
            participation_rate = (stats['statement_count'] / total_statements) * 100 if total_statements > 0 else 0
            avg_words_per_statement = stats['total_words'] / max(1, stats['statement_count'])
            
            # Performance score calculation
            performance_components = {
                'participation': min(100, participation_rate * 2),  # Cap at reasonable level
                'engagement': min(100, stats['questions_asked'] * 10),
                'contribution': min(100, stats['solutions_provided'] * 15),
                'responsibility': min(100, stats['actions_assigned'] * 20),
                'decision_making': min(100, stats['decisions_made'] * 25)
            }
            
            overall_performance = sum(performance_components.values()) / len(performance_components)
            
            team_metrics[speaker] = {
                'participation_rate': round(participation_rate, 1),
                'statement_count': stats['statement_count'],
                'avg_words_per_statement': round(avg_words_per_statement, 1),
                'questions_asked': stats['questions_asked'],
                'solutions_provided': stats['solutions_provided'],
                'actions_assigned': stats['actions_assigned'],
                'decisions_made': stats['decisions_made'],
                'performance_score': round(overall_performance, 1),
                'performance_components': {k: round(v, 1) for k, v in performance_components.items()}
            }
        
        # Team collaboration metrics
        collaboration_score = self._calculate_collaboration_score(items, speaker_stats)
        
        return {
            'team_size': len(speaker_stats),
            'total_participation': total_statements,
            'collaboration_score': collaboration_score,
            'individual_performance': team_metrics,
            'team_balance': self._calculate_team_balance(team_metrics),
            'leadership_indicators': self._identify_leadership_patterns(team_metrics),
            'recommendations': self._generate_team_recommendations(team_metrics, collaboration_score)
        }

    def _calculate_statement_sentiment(self, text: str) -> float:
        """Calculate sentiment score for a single statement"""
        words = text.lower().split()
        positive_score = 0
        negative_score = 0
        
        for word in words:
            # Check English positive words
            if word in self.positive_words['en']:
                positive_score += 1
            elif word in self.positive_words['tr']:
                positive_score += 1
            # Check negative words
            elif word in self.negative_words['en']:
                negative_score += 1
            elif word in self.negative_words['tr']:
                negative_score += 1
        
        # Normalize by text length
        total_words = len(words)
        if total_words == 0:
            return 0
        
        sentiment = (positive_score - negative_score) / max(1, total_words)
        return max(-1, min(1, sentiment * 10))  # Scale and clamp

    def _analyze_meeting_time(self, items: List[Dict]) -> Dict:
        """Analyze time-related meeting metrics"""
        timestamps = [item.get('ts', '') for item in items if item.get('ts')]
        
        if not timestamps:
            return {'duration_hours': 1, 'efficiency_score': 50}
        
        # Extract time components (assuming HH:MM:SS format)
        try:
            start_time = timestamps[0]
            end_time = timestamps[-1]
            
            # Simple duration calculation (assuming same day)
            start_parts = start_time.split(':')
            end_parts = end_time.split(':')
            
            start_minutes = int(start_parts[0]) * 60 + int(start_parts[1])
            end_minutes = int(end_parts[0]) * 60 + int(end_parts[1])
            
            duration_minutes = max(1, end_minutes - start_minutes)
            duration_hours = duration_minutes / 60
            
            # Efficiency based on duration (sweet spot around 30-60 minutes)
            if duration_minutes <= 30:
                efficiency_score = 80 + (30 - duration_minutes)  # Shorter is better up to a point
            elif duration_minutes <= 60:
                efficiency_score = 90  # Optimal range
            elif duration_minutes <= 120:
                efficiency_score = 90 - (duration_minutes - 60) * 0.5  # Gradual decline
            else:
                efficiency_score = max(20, 60 - (duration_minutes - 120) * 0.2)  # Steep decline for long meetings
            
            return {
                'duration_hours': duration_hours,
                'duration_minutes': duration_minutes,
                'efficiency_score': round(efficiency_score, 1)
            }
        except:
            return {'duration_hours': 1, 'efficiency_score': 50}

    def _analyze_content_quality(self, items: List[Dict]) -> Dict:
        """Analyze the quality and distribution of meeting content"""
        statement_lengths = []
        speaker_counts = defaultdict(int)
        
        for item in items:
            text = item.get('text', '')
            speaker = item.get('speaker', 'Unknown')
            
            statement_lengths.append(len(text.split()))
            speaker_counts[speaker] += 1
        
        avg_length = statistics.mean(statement_lengths) if statement_lengths else 0
        
        # Participation balance (how evenly distributed is the speaking time)
        total_statements = sum(speaker_counts.values())
        if total_statements > 0:
            participation_variance = statistics.variance([count/total_statements for count in speaker_counts.values()])
            participation_balance = max(0, 100 - (participation_variance * 1000))  # Lower variance = better balance
        else:
            participation_balance = 0
        
        # Quality score based on statement length and balance
        length_score = min(100, max(0, (avg_length - 5) * 10))  # Optimal around 10-15 words
        quality_score = (length_score + participation_balance) / 2
        
        return {
            'avg_length': round(avg_length, 1),
            'participation_balance': round(participation_balance, 1),
            'quality_score': round(quality_score, 1)
        }

    def _calculate_productivity_score(self, items: List[Dict], decisions: List[Dict], actions: List[Dict]) -> float:
        """Calculate how productive the meeting was"""
        if not items:
            return 0
        
        total_statements = len(items)
        productive_statements = 0
        
        for item in items:
            text = item.get('text', '').lower()
            
            # Count statements with productivity indicators
            if any(indicator in text for indicator in self.efficiency_indicators['positive']):
                productive_statements += 1
        
        # Base productivity from content
        content_productivity = (productive_statements / total_statements) * 100 if total_statements > 0 else 0
        
        # Bonus for actual outcomes
        outcome_bonus = min(50, (len(decisions) + len(actions)) * 5)
        
        return min(100, content_productivity + outcome_bonus)

    def _calculate_focus_score(self, items: List[Dict]) -> float:
        """Calculate how focused the meeting was (less confusion, more clarity)"""
        if not items:
            return 0
        
        confusion_count = 0
        total_statements = len(items)
        
        for item in items:
            text = item.get('text', '').lower()
            
            # Count confusion indicators
            if any(indicator in text for indicator in self.efficiency_indicators['negative']):
                confusion_count += 1
        
        # Focus score (inverse of confusion)
        focus_score = max(0, 100 - (confusion_count / total_statements * 200))
        return round(focus_score, 1)

    def _empty_efficiency_score(self) -> Dict:
        """Return empty efficiency score structure"""
        return {
            'overall_score': 0,
            'components': {},
            'metrics': {},
            'recommendations': []
        }

    def _empty_sentiment_analysis(self) -> Dict:
        """Return empty sentiment analysis structure"""
        return {
            'overall_sentiment': 0,
            'sentiment_stability': 0,
            'distribution': {},
            'speaker_sentiments': {},
            'sentiment_trend': 'stable',
            'emotional_indicators': {}
        }

    def _empty_team_analysis(self) -> Dict:
        """Return empty team analysis structure"""
        return {
            'team_size': 0,
            'total_participation': 0,
            'collaboration_score': 0,
            'individual_performance': {},
            'team_balance': 0,
            'leadership_indicators': {},
            'recommendations': []
        }

    def _generate_efficiency_recommendations(self, components: Dict) -> List[str]:
        """Generate actionable recommendations based on efficiency components"""
        recommendations = []
        
        if components.get('decision_making', 0) < 50:
            recommendations.append("Consider setting clearer decision-making processes and deadlines")
        
        if components.get('action_orientation', 0) < 50:
            recommendations.append("Focus on defining specific action items with owners and due dates")
        
        if components.get('focus_level', 0) < 60:
            recommendations.append("Prepare a clear agenda and stick to topics to improve focus")
        
        if components.get('time_management', 0) < 70:
            recommendations.append("Consider shorter, more focused meetings for better time management")
        
        return recommendations

    def _analyze_sentiment_trend(self, timeline_sentiments: List[Dict]) -> str:
        """Analyze how sentiment changed throughout the meeting"""
        if len(timeline_sentiments) < 3:
            return 'stable'
        
        first_half = timeline_sentiments[:len(timeline_sentiments)//2]
        second_half = timeline_sentiments[len(timeline_sentiments)//2:]
        
        first_avg = statistics.mean([s['sentiment'] for s in first_half])
        second_avg = statistics.mean([s['sentiment'] for s in second_half])
        
        diff = second_avg - first_avg
        
        if diff > 0.1:
            return 'improving'
        elif diff < -0.1:
            return 'declining'
        else:
            return 'stable'

    def _detect_emotional_indicators(self, items: List[Dict]) -> Dict:
        """Detect specific emotional patterns in the meeting"""
        excitement_words = ['excited', 'amazing', 'fantastic', 'heyecanlı', 'muhteşem']
        concern_words = ['worried', 'concerned', 'problem', 'endişeli', 'sorun']
        agreement_words = ['agree', 'exactly', 'right', 'katılıyorum', 'doğru']
        
        indicators = {'excitement': 0, 'concern': 0, 'agreement': 0}
        
        for item in items:
            text = item.get('text', '').lower()
            
            for word in excitement_words:
                if word in text:
                    indicators['excitement'] += 1
            
            for word in concern_words:
                if word in text:
                    indicators['concern'] += 1
            
            for word in agreement_words:
                if word in text:
                    indicators['agreement'] += 1
        
        return indicators

    def _calculate_collaboration_score(self, items: List[Dict], speaker_stats: Dict) -> float:
        """Calculate how well the team collaborated"""
        if len(speaker_stats) < 2:
            return 0
        
        # Look for collaborative language
        collaborative_phrases = [
            'let\'s', 'we should', 'together', 'team', 'collaborate',
            'hep birlikte', 'takım', 'işbirliği', 'beraber'
        ]
        
        collaboration_mentions = 0
        total_statements = len(items)
        
        for item in items:
            text = item.get('text', '').lower()
            if any(phrase in text for phrase in collaborative_phrases):
                collaboration_mentions += 1
        
        # Base collaboration score
        base_score = (collaboration_mentions / max(1, total_statements)) * 100
        
        # Bonus for balanced participation
        participation_rates = [stats['statement_count'] for stats in speaker_stats.values()]
        if len(participation_rates) > 1:
            participation_balance = 100 - (statistics.stdev(participation_rates) / statistics.mean(participation_rates) * 50)
            balance_bonus = max(0, participation_balance - 50)
        else:
            balance_bonus = 0
        
        return min(100, base_score + balance_bonus)

    def _calculate_team_balance(self, team_metrics: Dict) -> float:
        """Calculate how balanced the team participation is"""
        if not team_metrics:
            return 0
        
        participation_rates = [metrics['participation_rate'] for metrics in team_metrics.values()]
        
        if len(participation_rates) < 2:
            return 100
        
        # Calculate coefficient of variation (lower is more balanced)
        mean_participation = statistics.mean(participation_rates)
        std_participation = statistics.stdev(participation_rates)
        
        if mean_participation == 0:
            return 0
        
        cv = std_participation / mean_participation
        balance_score = max(0, 100 - (cv * 100))
        
        return round(balance_score, 1)

    def _identify_leadership_patterns(self, team_metrics: Dict) -> Dict:
        """Identify leadership patterns in the team"""
        if not team_metrics:
            return {}
        
        # Sort by performance score
        sorted_performers = sorted(team_metrics.items(), key=lambda x: x[1]['performance_score'], reverse=True)
        
        leaders = {}
        for speaker, metrics in sorted_performers[:3]:  # Top 3 performers
            leadership_indicators = []
            
            if metrics['decisions_made'] > 0:
                leadership_indicators.append('decision_maker')
            if metrics['solutions_provided'] > 0:
                leadership_indicators.append('solution_provider')
            if metrics['participation_rate'] > 25:
                leadership_indicators.append('active_participant')
            if metrics['actions_assigned'] > 0:
                leadership_indicators.append('task_owner')
            
            if leadership_indicators:
                leaders[speaker] = {
                    'performance_score': metrics['performance_score'],
                    'leadership_traits': leadership_indicators
                }
        
        return leaders

    def _generate_team_recommendations(self, team_metrics: Dict, collaboration_score: float) -> List[str]:
        """Generate team performance recommendations"""
        recommendations = []
        
        if collaboration_score < 50:
            recommendations.append("Encourage more collaborative language and team-focused discussions")
        
        # Check for participation imbalance
        participation_rates = [metrics['participation_rate'] for metrics in team_metrics.values()]
        if participation_rates and max(participation_rates) - min(participation_rates) > 50:
            recommendations.append("Work on balancing participation - encourage quieter members to contribute more")
        
        # Check for low engagement
        avg_questions = statistics.mean([metrics['questions_asked'] for metrics in team_metrics.values()])
        if avg_questions < 1:
            recommendations.append("Encourage more questions and clarifications to improve engagement")
        
        return recommendations
