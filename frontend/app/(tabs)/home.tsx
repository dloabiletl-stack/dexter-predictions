import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  RefreshControl,
  Image,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { matchesAPI } from '../../src/utils/api';
import { useAuthStore } from '../../src/store/authStore';
import { Match } from '../../src/types';

export default function HomeScreen() {
  const { user } = useAuthStore();
  const [matches, setMatches] = useState<Match[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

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

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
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
        <View>
          <Text style={styles.greeting}>Welcome back,</Text>
          <Text style={styles.userName}>{user?.name || 'User'}</Text>
        </View>
        <View style={styles.statusBadge}>
          <Text style={[styles.statusText, user?.is_premium && styles.premiumText]}>
            {user?.is_premium ? 'PREMIUM' : 'FREE'}
          </Text>
        </View>
      </View>

      {!user?.is_premium && (
        <View style={styles.limitBanner}>
          <Ionicons name="information-circle" size={20} color="#FFC107" />
          <Text style={styles.limitText}>
            {3 - (user?.predictions_today || 0)} predictions remaining today
          </Text>
        </View>
      )}

      <ScrollView
        style={styles.scrollView}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor="#00C853" />}
      >
        <Text style={styles.sectionTitle}>Today's Matches</Text>

        {matches.length === 0 ? (
          <View style={styles.emptyState}>
            <Ionicons name="calendar-outline" size={48} color="#888" />
            <Text style={styles.emptyText}>No matches available today</Text>
          </View>
        ) : (
          matches.map((match) => (
            <View key={match.id} style={styles.matchCard}>
              <View style={styles.matchHeader}>
                <View style={styles.leagueInfo}>
                  <Image source={{ uri: match.league_logo }} style={styles.leagueLogo} />
                  <Text style={styles.leagueName}>{match.league}</Text>
                </View>
                <Text style={styles.matchDate}>{formatDate(match.date)}</Text>
              </View>

              <View style={styles.teamsContainer}>
                <View style={styles.team}>
                  <Image source={{ uri: match.home_logo }} style={styles.teamLogo} />
                  <Text style={styles.teamName}>{match.home_team}</Text>
                </View>

                <View style={styles.vsContainer}>
                  <Text style={styles.vsText}>VS</Text>
                </View>

                <View style={styles.team}>
                  <Image source={{ uri: match.away_logo }} style={styles.teamLogo} />
                  <Text style={styles.teamName}>{match.away_team}</Text>
                </View>
              </View>

              <View style={styles.venueContainer}>
                <Ionicons name="location-outline" size={14} color="#888" />
                <Text style={styles.venueText}>{match.venue}</Text>
              </View>
            </View>
          ))
        )}
      </ScrollView>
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
  greeting: {
    fontSize: 14,
    color: '#888',
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 4,
  },
  statusBadge: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    backgroundColor: '#2a2f4a',
  },
  statusText: {
    color: '#888',
    fontSize: 12,
    fontWeight: '600',
  },
  premiumText: {
    color: '#FFD700',
  },
  limitBanner: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#2a1f00',
    padding: 12,
    gap: 8,
  },
  limitText: {
    color: '#FFC107',
    fontSize: 14,
  },
  scrollView: {
    flex: 1,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    padding: 20,
    paddingBottom: 12,
  },
  matchCard: {
    backgroundColor: '#1a1f3a',
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2f4a',
  },
  matchHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  leagueInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  leagueLogo: {
    width: 20,
    height: 20,
  },
  leagueName: {
    color: '#00C853',
    fontSize: 14,
    fontWeight: '600',
  },
  matchDate: {
    color: '#888',
    fontSize: 12,
  },
  teamsContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  team: {
    flex: 1,
    alignItems: 'center',
    gap: 8,
  },
  teamLogo: {
    width: 48,
    height: 48,
  },
  teamName: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
    textAlign: 'center',
  },
  vsContainer: {
    paddingHorizontal: 16,
  },
  vsText: {
    color: '#888',
    fontSize: 16,
    fontWeight: 'bold',
  },
  venueContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    marginTop: 8,
  },
  venueText: {
    color: '#888',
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
});
