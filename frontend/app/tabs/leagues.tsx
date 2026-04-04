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
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { leaguesAPI } from '../../src/utils/api';
import { useAuthStore } from '../../src/store/authStore';
import { League, LeagueLeader } from '../../src/types';

export default function LeaguesScreen() {
  const { user } = useAuthStore();
  const [leagues, setLeagues] = useState<League[]>([]);
  const [leaders, setLeaders] = useState<LeagueLeader[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState<'all' | 'leaders'>('all');

  const loadLeagues = async () => {
    try {
      const response = await leaguesAPI.getAll();
      setLeagues(response.data.leagues);
    } catch (error) {
      console.error('Error loading leagues:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const loadLeaders = async () => {
    if (!user?.is_premium) {
      Alert.alert(
        'Premium Feature',
        'Upgrade to Premium to view all league leaders!',
        [{ text: 'OK' }]
      );
      return;
    }

    setLoading(true);
    try {
      const response = await leaguesAPI.getAllLeaders();
      setLeaders(response.data.leaders);
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to load leaders');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLeagues();
  }, []);

  useEffect(() => {
    if (activeTab === 'leaders') {
      loadLeaders();
    }
  }, [activeTab]);

  const onRefresh = () => {
    setRefreshing(true);
    if (activeTab === 'all') {
      loadLeagues();
    } else {
      loadLeaders();
    }
  };

  if (loading && leagues.length === 0) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#00C853" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Leagues</Text>
        {user?.is_premium && (
          <View style={styles.premiumBadge}>
            <Ionicons name="star" size={16} color="#FFD700" />
            <Text style={styles.premiumText}>PREMIUM</Text>
          </View>
        )}
      </View>

      <View style={styles.tabsContainer}>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'all' && styles.tabActive]}
          onPress={() => setActiveTab('all')}
        >
          <Text style={[styles.tabText, activeTab === 'all' && styles.tabTextActive]}>
            All Leagues
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'leaders' && styles.tabActive]}
          onPress={() => setActiveTab('leaders')}
        >
          <View style={styles.tabContent}>
            <Text style={[styles.tabText, activeTab === 'leaders' && styles.tabTextActive]}>
              League Leaders
            </Text>
            {!user?.is_premium && (
              <Ionicons name="lock-closed" size={16} color="#888" />
            )}
          </View>
        </TouchableOpacity>
      </View>

      <ScrollView
        style={styles.scrollView}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor="#00C853" />
        }
      >
        {activeTab === 'all' ? (
          leagues.length === 0 ? (
            <View style={styles.emptyState}>
              <Ionicons name="trophy-outline" size={48} color="#888" />
              <Text style={styles.emptyText}>No leagues available</Text>
            </View>
          ) : (
            leagues.map((league) => (
              <View key={league.id} style={styles.leagueCard}>
                <View style={styles.leagueHeader}>
                  <Image source={{ uri: league.logo }} style={styles.leagueLogo} />
                  <View style={styles.leagueInfo}>
                    <Text style={styles.leagueName}>{league.name}</Text>
                    <View style={styles.countryInfo}>
                      <Image source={{ uri: league.flag }} style={styles.countryFlag} />
                      <Text style={styles.countryName}>{league.country}</Text>
                    </View>
                  </View>
                </View>
              </View>
            ))
          )
        ) : (
          <View>
            {!user?.is_premium ? (
              <View style={styles.premiumPrompt}>
                <Ionicons name="lock-closed" size={48} color="#FFD700" />
                <Text style={styles.premiumPromptTitle}>Premium Feature</Text>
                <Text style={styles.premiumPromptText}>
                  Upgrade to Premium to view current leaders from all major leagues worldwide!
                </Text>
                <TouchableOpacity style={styles.upgradeButton}>
                  <Text style={styles.upgradeButtonText}>Upgrade to Premium</Text>
                </TouchableOpacity>
              </View>
            ) : loading ? (
              <View style={styles.centerContainer}>
                <ActivityIndicator size="large" color="#00C853" />
              </View>
            ) : leaders.length === 0 ? (
              <View style={styles.emptyState}>
                <Ionicons name="trophy-outline" size={48} color="#888" />
                <Text style={styles.emptyText}>No leaders available</Text>
              </View>
            ) : (
              leaders.map((leader, index) => (
                <View key={index} style={styles.leaderCard}>
                  <View style={styles.leaderRank}>
                    <Ionicons name="trophy" size={24} color="#FFD700" />
                    <Text style={styles.rankText}>1st</Text>
                  </View>
                  <Image source={{ uri: leader.logo }} style={styles.teamLogo} />
                  <View style={styles.leaderInfo}>
                    <Text style={styles.teamName}>{leader.team}</Text>
                    <View style={styles.statsRow}>
                      <View style={styles.stat}>
                        <Text style={styles.statLabel}>Points</Text>
                        <Text style={styles.statValue}>{leader.points}</Text>
                      </View>
                      <View style={styles.stat}>
                        <Text style={styles.statLabel}>Played</Text>
                        <Text style={styles.statValue}>{leader.played}</Text>
                      </View>
                      <View style={styles.stat}>
                        <Text style={styles.statLabel}>Won</Text>
                        <Text style={styles.statValue}>{leader.won}</Text>
                      </View>
                    </View>
                    <View style={styles.formContainer}>
                      <Text style={styles.formLabel}>Form: </Text>
                      {leader.form?.split('').map((result, i) => (
                        <View
                          key={i}
                          style={[
                            styles.formBadge,
                            result === 'W' && styles.formWin,
                            result === 'D' && styles.formDraw,
                            result === 'L' && styles.formLoss,
                          ]}
                        >
                          <Text style={styles.formText}>{result}</Text>
                        </View>
                      ))}
                    </View>
                  </View>
                </View>
              ))
            )}
          </View>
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
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 60,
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
  premiumBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#2a2f4a',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    gap: 4,
  },
  premiumText: {
    color: '#FFD700',
    fontSize: 12,
    fontWeight: '600',
  },
  tabsContainer: {
    flexDirection: 'row',
    backgroundColor: '#1a1f3a',
    paddingHorizontal: 20,
    gap: 12,
  },
  tab: {
    flex: 1,
    paddingVertical: 12,
    alignItems: 'center',
    borderBottomWidth: 2,
    borderBottomColor: 'transparent',
  },
  tabActive: {
    borderBottomColor: '#00C853',
  },
  tabContent: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  tabText: {
    color: '#888',
    fontSize: 14,
    fontWeight: '600',
  },
  tabTextActive: {
    color: '#00C853',
  },
  scrollView: {
    flex: 1,
  },
  leagueCard: {
    backgroundColor: '#1a1f3a',
    marginHorizontal: 20,
    marginTop: 16,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2f4a',
  },
  leagueHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  leagueLogo: {
    width: 48,
    height: 48,
  },
  leagueInfo: {
    flex: 1,
  },
  leagueName: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 4,
  },
  countryInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  countryFlag: {
    width: 20,
    height: 15,
  },
  countryName: {
    color: '#888',
    fontSize: 14,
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
  premiumPrompt: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 40,
    paddingVertical: 60,
  },
  premiumPromptTitle: {
    color: '#fff',
    fontSize: 24,
    fontWeight: 'bold',
    marginTop: 16,
    marginBottom: 8,
  },
  premiumPromptText: {
    color: '#888',
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20,
    marginBottom: 24,
  },
  upgradeButton: {
    backgroundColor: '#FFD700',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 24,
  },
  upgradeButtonText: {
    color: '#0a0e27',
    fontSize: 16,
    fontWeight: '600',
  },
  leaderCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1f3a',
    marginHorizontal: 20,
    marginTop: 16,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#2a2f4a',
    gap: 12,
  },
  leaderRank: {
    alignItems: 'center',
    gap: 4,
  },
  rankText: {
    color: '#FFD700',
    fontSize: 12,
    fontWeight: 'bold',
  },
  teamLogo: {
    width: 48,
    height: 48,
  },
  leaderInfo: {
    flex: 1,
  },
  teamName: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 8,
  },
  statsRow: {
    flexDirection: 'row',
    gap: 16,
    marginBottom: 8,
  },
  stat: {
    alignItems: 'center',
  },
  statLabel: {
    color: '#888',
    fontSize: 10,
  },
  statValue: {
    color: '#00C853',
    fontSize: 14,
    fontWeight: 'bold',
  },
  formContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  formLabel: {
    color: '#888',
    fontSize: 12,
  },
  formBadge: {
    width: 20,
    height: 20,
    borderRadius: 4,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#888',
  },
  formWin: {
    backgroundColor: '#00C853',
  },
  formDraw: {
    backgroundColor: '#FFC107',
  },
  formLoss: {
    backgroundColor: '#F44336',
  },
  formText: {
    color: '#fff',
    fontSize: 10,
    fontWeight: 'bold',
  },
});
