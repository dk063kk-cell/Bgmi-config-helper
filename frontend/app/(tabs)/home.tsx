import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, Pressable, ActivityIndicator, RefreshControl, TextInput } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { useAuth } from '../../contexts/AuthContext';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';
import Constants from 'expo-constants';

const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;

interface Config {
  _id: string;
  name: string;
  version: string;
  description: string;
  price: number;
  safety_status: string;
  purchased: boolean;
}

export default function Home() {
  const [configs, setConfigs] = useState<Config[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const { user, token } = useAuth();
  const router = useRouter();

  useEffect(() => {
    loadConfigs();
  }, []);

  const loadConfigs = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/configs`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setConfigs(response.data);
    } catch (error) {
      console.error('Error loading configs:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadConfigs();
  };

  const renderConfig = ({ item }: { item: Config }) => (
    <Pressable 
      style={styles.configCard}
      onPress={() => router.push(`/config/${item._id}`)}
    >
      <View style={styles.configHeader}>
        <View style={{ flex: 1 }}>
          <Text style={styles.configName}>{item.name}</Text>
          <Text style={styles.configVersion}>Version {item.version}</Text>
        </View>
        <View style={[
          styles.statusBadge,
          item.safety_status === 'Tested & Safe' ? styles.statusSafe : styles.statusTesting
        ]}>
          <Text style={styles.statusText}>{item.safety_status}</Text>
        </View>
      </View>
      
      <Text style={styles.configDescription} numberOfLines={2}>{item.description}</Text>
      
      <View style={styles.configFooter}>
        <View style={styles.priceContainer}>
          <Ionicons name="diamond" size={16} color="#FF6B00" />
          <Text style={styles.priceText}>{item.price} Credits</Text>
        </View>
        {item.purchased && (
          <View style={styles.purchasedBadge}>
            <Ionicons name="checkmark-circle" size={16} color="#00FF00" />
            <Text style={styles.purchasedText}>Purchased</Text>
          </View>
        )}
      </View>
    </Pressable>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#FF6B00" />
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <View>
          <Text style={styles.title}>BGMI Configs</Text>
          <Text style={styles.subtitle}>Safe & Tested Files</Text>
        </View>
        {user?.role === 'admin' && (
          <Pressable onPress={() => router.push('/admin')} style={styles.adminButton}>
            <Ionicons name="settings" size={24} color="#FF6B00" />
          </Pressable>
        )}
      </View>

      <FlatList
        data={configs}
        renderItem={renderConfig}
        keyExtractor={item => item._id}
        contentContainerStyle={styles.listContent}
        refreshControl={
          <RefreshControl 
            refreshing={refreshing} 
            onRefresh={onRefresh}
            tintColor="#FF6B00"
          />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="folder-open-outline" size={64} color="#666" />
            <Text style={styles.emptyText}>No configs available</Text>
          </View>
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0a0a',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0a0a0a',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#333',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#FF6B00',
  },
  subtitle: {
    fontSize: 14,
    color: '#888',
    marginTop: 4,
  },
  adminButton: {
    padding: 8,
  },
  listContent: {
    padding: 16,
  },
  configCard: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#333',
  },
  configHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  configName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  configVersion: {
    fontSize: 12,
    color: '#888',
  },
  statusBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
  },
  statusSafe: {
    backgroundColor: 'rgba(0, 255, 0, 0.2)',
  },
  statusTesting: {
    backgroundColor: 'rgba(255, 165, 0, 0.2)',
  },
  statusText: {
    fontSize: 10,
    fontWeight: 'bold',
    color: '#fff',
  },
  configDescription: {
    fontSize: 14,
    color: '#aaa',
    marginBottom: 12,
    lineHeight: 20,
  },
  configFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  priceContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  priceText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#FF6B00',
  },
  purchasedBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  purchasedText: {
    fontSize: 12,
    color: '#00FF00',
    fontWeight: 'bold',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    color: '#666',
    fontSize: 16,
    marginTop: 16,
  },
});