import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  RefreshControl,
  Alert,
  Modal,
  Image,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { matchesAPI, predictionsAPI } from '../../src/utils/api';
import { useAuthStore } from '../../src/store/authStore';
import { Match, Prediction } from '../../src/types';

const PREDICTION_TYPES = [
  { id: 'match_winner', label: 'Match Winner', icon: 'trophy' },
  { id: 'correct_score', label: 'Correct Score', icon: 'calculator' },
  { id: 'over_under', label: 'Over/Under', icon: 'trending-up' },
  { id: 'btts', label: 'Both Teams Score', icon: 'football' },
  { id: 'double_chance', label: 'Double Chance', icon: 'shield' },
  { id: 'corners', label: 'Corners', icon: 'flag' },
  { id: 'bookings', label: 'Bookings', icon: 'card' },
  { id: 'first_10_min', label: 'First 10 Min', icon: 'timer' },
  { id: 'combo', label: 'Combo Prediction', icon: 'star' },
];

export default function PredictionsScreen() {
  const { user } = useAuthStore();
  const [matches, setMatches] = useState<Match[]>([]);
  const [selectedMatch, setSelectedMatch] = useState<Match | null>(null);
  const [selectedTypes, setSelectedTypes] = useState<string[]>([]);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [showModal, setShowModal] = useState(false);

  const loadMatches = async () => {
    try {
      const response = await matchesAPI.getUpcoming();
      setMatches(response.data.matches);
    } catch (error) {
      console.error('Error loading matches:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadMatches();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadMatches();
  };

  const togglePredictionType = (typeId: string) => {
    if (selectedTypes.includes(typeId)) {
      setSelectedTypes(selectedTypes.filter(t => t !== typeId));
    } else {
      setSelectedTypes([...selectedTypes, typeId]);
    }
  };

  const handleGeneratePredictions = async () => {
    if (!selectedMatch || selectedTypes.length === 0) {
      Alert.alert('Error', 'Please select prediction types');
      return;
    }

    if (!user?.is_premium && (user?.predictions_today || 0) >= 3) {
      Alert.alert(
        'Limit Reached',
        'You have reached your daily prediction limit. Upgrade to Premium for unlimited predictions!'
      );
      return;
    }

    setGenerating(true);
    try {
      const response = await predictionsAPI.generate({
        fixture_id: selectedMatch.id,
        prediction_types: selectedTypes,
      });
      setPredictions(response.data.predictions);
      setShowModal(false);
      Alert.alert('Success', 'Predictions generated successfully!');
    } catch (error: any) {
      Alert.alert(
        'Error',
        error.response?.data?.detail || 'Failed to generate predictions'
      );
    } finally {
      setGenerating(false);
    }
  };

  const openPredictionModal = (match: Match) => {
    setSelectedMatch(match);
    setSelectedTypes([]);
    setPredictions([]);
    setShowModal(true);
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#00C853" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Generate Predictions</Text>
        {!user?.is_premium && (
          <View style={styles.limitBadge}>
            <Text style={styles.limitText}>
              {3 - (user?.predictions_today || 0)}/3 left
            </Text>
          </View>
        )}
      </View>

      <ScrollView
        style={styles.scrollView}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor="#00C853" />
        }
      >
        <Text style={styles.sectionTitle}>Select a Match</Text>

        {matches.length === 0 ? (
          <View style={styles.emptyState}>
            <Ionicons name="calendar-outline" size={48} color="#888" />
            <Text style={styles.emptyText}>No matches available</Text>
          </View>
        ) : (
          matches.map((match) => (
            <TouchableOpacity
              key={match.id}
              style={styles.matchCard}
              onPress={() => openPredictionModal(match)}
            >
              <View style={styles.teamsRow}>
                <View style={styles.teamInfo}>
                  <Image source={{ uri: match.home_logo }} style={styles.teamLogo} />
                  <Text style={styles.teamName}>{match.home_team}</Text>
                </View>
                <Text style={styles.vsText}>vs</Text>
                <View style={styles.teamInfo}>
                  <Image source={{ uri: match.away_logo }} style={styles.teamLogo} />
                  <Text style={styles.teamName}>{match.away_team}</Text>
                </View>
              </View>
              <View style={styles.matchFooter}>
                <Text style={styles.leagueText}>{match.league}</Text>
                <Ionicons name="chevron-forward" size={20} color="#00C853" />
              </View>
            </TouchableOpacity>
          ))
        )}

        {predictions.length > 0 && (
          <View style={styles.predictionsContainer}>
            <Text style={styles.sectionTitle}>Generated Predictions</Text>
            {predictions.map((pred, index) => (
              <View key={index} style={styles.predictionCard}>
                <Text style={styles.predTypeTitle}>{pred.type.replace('_', ' ').toUpperCase()}</Text>
                
                <View style={styles.algorithmSection}>
                  <View style={styles.algorithmHeader}>
                    <Ionicons name="calculator" size={20} color="#00C853" />
                    <Text style={styles.algorithmTitle}>Statistical Analysis</Text>
                  </View>
                  <Text style={styles.predictionValue}>{pred.statistical.value}</Text>
                  <View style={styles.confidenceContainer}>
                    <View style={[styles.confidenceBar, { width: `${pred.statistical.confidence}%` }]} />
                    <Text style={styles.confidenceText}>{pred.statistical.confidence}% confidence</Text>
                  </View>
                  <Text style={styles.reasoning}>{pred.statistical.reasoning}</Text>
                </View>

                <View style={styles.algorithmSection}>
                  <View style={styles.algorithmHeader}>
                    <Ionicons name="sparkles" size={20} color="#FFD700" />
                    <Text style={styles.algorithmTitle}>AI Prediction</Text>
                  </View>
                  <Text style={styles.predictionValue}>{pred.ai.value}</Text>
                  <View style={styles.confidenceContainer}>
                    <View style={[styles.confidenceBar, { width: `${pred.ai.confidence}%`, backgroundColor: '#FFD700' }]} />
                    <Text style={styles.confidenceText}>{pred.ai.confidence}% confidence</Text>
                  </View>
                  <Text style={styles.reasoning}>{pred.ai.reasoning}</Text>
                </View>
              </View>
            ))}
          </View>
        )}
      </ScrollView>

      {/* Prediction Types Modal */}
      <Modal
        visible={showModal}
        animationType="slide"
        transparent
        onRequestClose={() => setShowModal(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Select Prediction Types</Text>
              <TouchableOpacity onPress={() => setShowModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            {selectedMatch && (
              <View style={styles.matchInfo}>
                <Text style={styles.matchInfoText}>
                  {selectedMatch.home_team} vs {selectedMatch.away_team}
                </Text>
              </View>
            )}

            <ScrollView style={styles.typesGrid}>
              {PREDICTION_TYPES.map((type) => (
                <TouchableOpacity
                  key={type.id}
                  style={[
                    styles.typeCard,
                    selectedTypes.includes(type.id) && styles.typeCardSelected,
                  ]}
                  onPress={() => togglePredictionType(type.id)}
                >
                  <Ionicons
                    name={type.icon as any}
                    size={24}
                    color={selectedTypes.includes(type.id) ? '#00C853' : '#888'}
                  />
                  <Text
                    style={[
                      styles.typeLabel,
                      selectedTypes.includes(type.id) && styles.typeLabelSelected,
                    ]}
                  >
                    {type.label}
                  </Text>
                </TouchableOpacity>
              ))}
            </ScrollView>

            <TouchableOpacity
              style={[styles.generateButton, generating && styles.buttonDisabled]}
              onPress={handleGeneratePredictions}
              disabled={generating}
            >
              {generating ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.generateButtonText}>Generate Predictions</Text>
              )}
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0e27',
  },
  centerContainer: {
    flex: 1,
    backgroundColor: '#0a0e27',
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    paddingTop: 60,
    backgroundColor: '#1a1f3a',
    borderBottomWidth: 1,
    borderBottomColor: '#2a2f4a',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  limitBadge: {
    backgroundColor: '#2a2f4a',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
  },
  limitText: {
    color: '#00C853',
    fontSize: 12,
    fontWeight: '600',
  },
  scrollView: {
    flex: 1,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    padding: 20,
    paddingBottom: 12,
  },
  matchCard: {
    backgroundColor: '#1a1f3a',
    marginHorizontal: 20,
    marginBottom: 12,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2f4a',
  },
  teamsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  teamInfo: {
    flex: 1,
    alignItems: 'center',
    gap: 8,
  },
  teamLogo: {
    width: 36,
    height: 36,
  },
  teamName: {
    color: '#fff',
    fontSize: 12,
    textAlign: 'center',
  },
  vsText: {
    color: '#888',
    fontSize: 14,
    fontWeight: 'bold',
    paddingHorizontal: 8,
  },
  matchFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  leagueText: {
    color: '#00C853',
    fontSize: 12,
  },
  emptyState: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    color: '#888',
    fontSize: 16,
    marginTop: 16,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#1a1f3a',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    maxHeight: '80%',
    paddingBottom: 32,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#2a2f4a',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  matchInfo: {
    padding: 16,
    backgroundColor: '#0a0e27',
    marginHorizontal: 20,
    marginTop: 16,
    borderRadius: 12,
  },
  matchInfoText: {
    color: '#fff',
    fontSize: 14,
    textAlign: 'center',
  },
  typesGrid: {
    padding: 20,
    maxHeight: 300,
  },
  typeCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#0a0e27',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    borderWidth: 2,
    borderColor: '#2a2f4a',
    gap: 12,
  },
  typeCardSelected: {
    borderColor: '#00C853',
    backgroundColor: '#0a1a0f',
  },
  typeLabel: {
    color: '#888',
    fontSize: 14,
    fontWeight: '600',
  },
  typeLabelSelected: {
    color: '#00C853',
  },
  generateButton: {
    backgroundColor: '#00C853',
    marginHorizontal: 20,
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  generateButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  predictionsContainer: {
    marginTop: 24,
  },
  predictionCard: {
    backgroundColor: '#1a1f3a',
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2f4a',
  },
  predTypeTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 16,
    textAlign: 'center',
  },
  algorithmSection: {
    backgroundColor: '#0a0e27',
    padding: 12,
    borderRadius: 8,
    marginBottom: 12,
  },
  algorithmHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 8,
  },
  algorithmTitle: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  predictionValue: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  confidenceContainer: {
    marginBottom: 8,
  },
  confidenceBar: {
    height: 4,
    backgroundColor: '#00C853',
    borderRadius: 2,
    marginBottom: 4,
  },
  confidenceText: {
    color: '#888',
    fontSize: 12,
  },
  reasoning: {
    color: '#bbb',
    fontSize: 12,
    lineHeight: 18,
  },
});
