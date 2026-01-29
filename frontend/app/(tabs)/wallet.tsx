import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, Pressable, TextInput, Alert, RefreshControl, ActivityIndicator } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useAuth } from '../../contexts/AuthContext';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import axios from 'axios';
import Constants from 'expo-constants';
import { format } from 'date-fns';

const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;

interface Transaction {
  _id: string;
  type: string;
  amount: number;
  description: string;
  timestamp: string;
}

export default function Wallet() {
  const { user, token, refreshUser } = useAuth();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [couponCode, setCouponCode] = useState('');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [billingPacks, setBillingPacks] = useState<any[]>([]);
  const router = useRouter();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [transactionsRes, packsRes] = await Promise.all([
        axios.get(`${BACKEND_URL}/api/wallet/transactions`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`${BACKEND_URL}/api/billing-packs`)
      ]);
      setTransactions(transactionsRes.data);
      setBillingPacks(packsRes.data);
    } catch (error) {
      console.error('Error loading wallet data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await refreshUser();
    await loadData();
  };

  const handleRedeemCoupon = async () => {
    if (!couponCode.trim()) {
      Alert.alert('Error', 'Please enter a coupon code');
      return;
    }

    try {
      const response = await axios.post(
        `${BACKEND_URL}/api/coupons/redeem`,
        { code: couponCode },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      Alert.alert('Success', `${response.data.credits_added} credits added!`);
      setCouponCode('');
      await refreshUser();
      await loadData();
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Invalid coupon code');
    }
  };

  const handlePurchasePack = async (packId: string) => {
    Alert.alert(
      'Purchase Pack',
      'In production, this will use Google Play Billing. For now, credits will be added directly.',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Purchase', 
          onPress: async () => {
            try {
              const response = await axios.post(
                `${BACKEND_URL}/api/billing/purchase`,
                { pack_id: packId },
                { headers: { Authorization: `Bearer ${token}` } }
              );
              Alert.alert('Success', `${response.data.credits_added} credits added!`);
              await refreshUser();
              await loadData();
            } catch (error: any) {
              Alert.alert('Error', error.response?.data?.detail || 'Purchase failed');
            }
          }
        }
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#FF6B00" />
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView 
        contentContainerStyle={styles.scrollContent}
        refreshControl={
          <RefreshControl 
            refreshing={refreshing} 
            onRefresh={onRefresh}
            tintColor="#FF6B00"
          />
        }
      >
        <View style={styles.balanceCard}>
          <Ionicons name="wallet" size={32} color="#FF6B00" />
          <Text style={styles.balanceLabel}>Your Balance</Text>
          <Text style={styles.balanceAmount}>{user?.wallet_balance || 0}</Text>
          <Text style={styles.balanceUnit}>Credits (₹{user?.wallet_balance || 0})</Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Redeem Coupon</Text>
          <View style={styles.couponContainer}>
            <TextInput
              style={styles.couponInput}
              placeholder="Enter coupon code"
              placeholderTextColor="#666"
              value={couponCode}
              onChangeText={setCouponCode}
              autoCapitalize="characters"
            />
            <Pressable style={styles.redeemButton} onPress={handleRedeemCoupon}>
              <Text style={styles.redeemButtonText}>Redeem</Text>
            </Pressable>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Buy Credits</Text>
          {billingPacks.map(pack => (
            <Pressable 
              key={pack._id} 
              style={styles.packCard}
              onPress={() => handlePurchasePack(pack._id)}
            >
              <View>
                <Text style={styles.packName}>{pack.name}</Text>
                <Text style={styles.packCredits}>{pack.credits} Credits</Text>
              </View>
              <View style={styles.packPrice}>
                <Text style={styles.packPriceText}>₹{pack.inr_price}</Text>
              </View>
            </Pressable>
          ))}
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Transaction History</Text>
          {transactions.length === 0 ? (
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyText}>No transactions yet</Text>
            </View>
          ) : (
            transactions.map(transaction => (
              <View key={transaction._id} style={styles.transactionCard}>
                <View style={{ flex: 1 }}>
                  <Text style={styles.transactionDescription}>{transaction.description}</Text>
                  <Text style={styles.transactionDate}>
                    {format(new Date(transaction.timestamp), 'MMM dd, yyyy HH:mm')}
                  </Text>
                </View>
                <Text style={[
                  styles.transactionAmount,
                  transaction.amount > 0 ? styles.amountPositive : styles.amountNegative
                ]}>
                  {transaction.amount > 0 ? '+' : ''}{transaction.amount}
                </Text>
              </View>
            ))
          )}
        </View>
      </ScrollView>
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
  scrollContent: {
    padding: 16,
  },
  balanceCard: {
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    marginBottom: 24,
    borderWidth: 2,
    borderColor: '#FF6B00',
  },
  balanceLabel: {
    fontSize: 14,
    color: '#888',
    marginTop: 8,
  },
  balanceAmount: {
    fontSize: 48,
    fontWeight: 'bold',
    color: '#FF6B00',
    marginTop: 8,
  },
  balanceUnit: {
    fontSize: 14,
    color: '#888',
    marginTop: 4,
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 12,
  },
  couponContainer: {
    flexDirection: 'row',
    gap: 8,
  },
  couponInput: {
    flex: 1,
    backgroundColor: '#1a1a1a',
    borderWidth: 1,
    borderColor: '#333',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
  },
  redeemButton: {
    backgroundColor: '#FF6B00',
    borderRadius: 12,
    paddingHorizontal: 24,
    justifyContent: 'center',
  },
  redeemButtonText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  packCard: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#333',
  },
  packName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  packCredits: {
    fontSize: 14,
    color: '#888',
  },
  packPrice: {
    backgroundColor: '#FF6B00',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
  },
  packPriceText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 18,
  },
  transactionCard: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#333',
  },
  transactionDescription: {
    fontSize: 14,
    color: '#fff',
    marginBottom: 4,
  },
  transactionDate: {
    fontSize: 12,
    color: '#666',
  },
  transactionAmount: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  amountPositive: {
    color: '#00FF00',
  },
  amountNegative: {
    color: '#FF6B00',
  },
  emptyContainer: {
    padding: 32,
    alignItems: 'center',
  },
  emptyText: {
    color: '#666',
    fontSize: 14,
  },
});