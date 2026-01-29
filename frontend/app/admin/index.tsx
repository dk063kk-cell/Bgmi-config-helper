import React, { useState } from 'react';
import { View, Text, StyleSheet, ScrollView, Pressable } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';

export default function AdminPanel() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<'popup' | 'configs' | 'coupons' | 'packs' | 'users' | 'notifications'>('popup');

  const tabs = [
    { id: 'popup', label: 'System Popup', icon: 'alert-circle' },
    { id: 'configs', label: 'Configs', icon: 'folder' },
    { id: 'coupons', label: 'Coupons', icon: 'ticket' },
    { id: 'packs', label: 'Billing Packs', icon: 'card' },
    { id: 'users', label: 'Users', icon: 'people' },
    { id: 'notifications', label: 'Send Notification', icon: 'notifications' },
  ];

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Pressable onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </Pressable>
        <Text style={styles.headerTitle}>Admin Panel</Text>
        <View style={{ width: 40 }} />
      </View>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.tabsContainer}>
        {tabs.map(tab => (
          <Pressable
            key={tab.id}
            style={[styles.tab, activeTab === tab.id && styles.tabActive]}
            onPress={() => setActiveTab(tab.id as any)}
          >
            <Ionicons 
              name={tab.icon as any} 
              size={20} 
              color={activeTab === tab.id ? '#FF6B00' : '#666'} 
            />
            <Text style={[styles.tabText, activeTab === tab.id && styles.tabTextActive]}>
              {tab.label}
            </Text>
          </Pressable>
        ))}
      </ScrollView>

      <ScrollView contentContainerStyle={styles.content}>
        {activeTab === 'popup' && <SystemPopupManager />}
        {activeTab === 'configs' && <ConfigsManager />}
        {activeTab === 'coupons' && <CouponsManager />}
        {activeTab === 'packs' && <PacksManager />}
        {activeTab === 'users' && <UsersManager />}
        {activeTab === 'notifications' && <NotificationsManager />}
      </ScrollView>
    </SafeAreaView>
  );
}

// System Popup Manager Component
function SystemPopupManager() {
  const [enabled, setEnabled] = useState(false);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  React.useEffect(() => {
    loadPopup();
  }, []);

  const loadPopup = async () => {
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      
      const response = await axios.get(`${BACKEND_URL}/api/system-popup`);
      setEnabled(response.data.enabled);
      setMessage(response.data.message);
    } catch (error) {
      console.error('Error loading popup:', error);
    }
  };

  const handleUpdate = async () => {
    setLoading(true);
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const AsyncStorage = require('@react-native-async-storage/async-storage').default;
      const { Alert } = require('react-native');
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      const token = await AsyncStorage.getItem('token');
      
      await axios.put(
        `${BACKEND_URL}/api/admin/system-popup`,
        { enabled, message },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      Alert.alert('Success', 'System popup updated');
    } catch (error: any) {
      const { Alert } = require('react-native');
      Alert.alert('Error', error.response?.data?.detail || 'Update failed');
    } finally {
      setLoading(false);
    }
  };

  const { TextInput } = require('react-native');

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>System Popup Control</Text>
      
      <View style={styles.toggleContainer}>
        <Text style={styles.label}>Popup Enabled</Text>
        <Pressable 
          style={[styles.toggle, enabled && styles.toggleActive]}
          onPress={() => setEnabled(!enabled)}
        >
          <View style={[styles.toggleThumb, enabled && styles.toggleThumbActive]} />
        </Pressable>
      </View>

      <Text style={styles.label}>Popup Message</Text>
      <TextInput
        style={styles.textArea}
        value={message}
        onChangeText={setMessage}
        multiline
        numberOfLines={6}
        placeholderTextColor="#666"
      />

      <Pressable 
        style={[styles.button, loading && styles.buttonDisabled]}
        onPress={handleUpdate}
        disabled={loading}
      >
        <Text style={styles.buttonText}>{loading ? 'Updating...' : 'Update Popup'}</Text>
      </Pressable>
    </View>
  );
}

// Configs Manager Component
function ConfigsManager() {
  const router = useRouter();
  const [configs, setConfigs] = useState<any[]>([]);

  React.useEffect(() => {
    loadConfigs();
  }, []);

  const loadConfigs = async () => {
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const AsyncStorage = require('@react-native-async-storage/async-storage').default;
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      const token = await AsyncStorage.getItem('token');
      
      const response = await axios.get(`${BACKEND_URL}/api/admin/configs`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setConfigs(response.data);
    } catch (error) {
      console.error('Error loading configs:', error);
    }
  };

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>Manage Configs ({configs.length})</Text>
      <Text style={styles.infoText}>Full admin panel coming soon. For now, use API or database directly.</Text>
    </View>
  );
}

// Coupons Manager Component
function CouponsManager() {
  const [coupons, setCoupons] = useState<any[]>([]);

  React.useEffect(() => {
    loadCoupons();
  }, []);

  const loadCoupons = async () => {
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const AsyncStorage = require('@react-native-async-storage/async-storage').default;
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      const token = await AsyncStorage.getItem('token');
      
      const response = await axios.get(`${BACKEND_URL}/api/admin/coupons`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCoupons(response.data);
    } catch (error) {
      console.error('Error loading coupons:', error);
    }
  };

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>Manage Coupons ({coupons.length})</Text>
      {coupons.map(coupon => (
        <View key={coupon._id} style={styles.card}>
          <Text style={styles.cardTitle}>{coupon.code}</Text>
          <Text style={styles.cardText}>Reward: {coupon.reward_credits} credits</Text>
          <Text style={styles.cardText}>Used: {coupon.used_count || 0} times</Text>
          <Text style={[styles.badge, coupon.enabled ? styles.badgeActive : styles.badgeInactive]}>
            {coupon.enabled ? 'Active' : 'Disabled'}
          </Text>
        </View>
      ))}
    </View>
  );
}

// Packs Manager Component
function PacksManager() {
  const [packs, setPacks] = useState<any[]>([]);

  React.useEffect(() => {
    loadPacks();
  }, []);

  const loadPacks = async () => {
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      
      const response = await axios.get(`${BACKEND_URL}/api/billing-packs`);
      setPacks(response.data);
    } catch (error) {
      console.error('Error loading packs:', error);
    }
  };

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>Billing Packs ({packs.length})</Text>
      {packs.map(pack => (
        <View key={pack._id} style={styles.card}>
          <Text style={styles.cardTitle}>{pack.name}</Text>
          <Text style={styles.cardText}>₹{pack.inr_price} = {pack.credits} Credits</Text>
          <Text style={styles.cardText}>Type: {pack.pack_type}</Text>
        </View>
      ))}
    </View>
  );
}

// Users Manager Component
function UsersManager() {
  const [users, setUsers] = useState<any[]>([]);

  React.useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const AsyncStorage = require('@react-native-async-storage/async-storage').default;
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      const token = await AsyncStorage.getItem('token');
      
      const response = await axios.get(`${BACKEND_URL}/api/admin/users`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUsers(response.data);
    } catch (error) {
      console.error('Error loading users:', error);
    }
  };

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>All Users ({users.length})</Text>
      {users.map(user => (
        <View key={user._id} style={styles.card}>
          <Text style={styles.cardTitle}>{user.email}</Text>
          <Text style={styles.cardText}>Balance: {user.wallet_balance} credits</Text>
          <Text style={[styles.badge, user.role === 'admin' ? styles.badgeAdmin : styles.badgeUser]}>
            {user.role.toUpperCase()}
          </Text>
        </View>
      ))}
    </View>
  );
}

// Notifications Manager Component
function NotificationsManager() {
  const [title, setTitle] = useState('');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!title || !message) {
      const { Alert } = require('react-native');
      Alert.alert('Error', 'Please fill all fields');
      return;
    }

    setLoading(true);
    try {
      const axios = require('axios').default;
      const Constants = require('expo-constants').default;
      const AsyncStorage = require('@react-native-async-storage/async-storage').default;
      const { Alert } = require('react-native');
      
      const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;
      const token = await AsyncStorage.getItem('token');
      
      await axios.post(
        `${BACKEND_URL}/api/admin/notifications/send`,
        { title, message },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      Alert.alert('Success', 'Notification sent to all users');
      setTitle('');
      setMessage('');
    } catch (error: any) {
      const { Alert } = require('react-native');
      Alert.alert('Error', error.response?.data?.detail || 'Send failed');
    } finally {
      setLoading(false);
    }
  };

  const { TextInput } = require('react-native');

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>Send Notification to All Users</Text>
      
      <Text style={styles.label}>Title</Text>
      <TextInput
        style={styles.input}
        value={title}
        onChangeText={setTitle}
        placeholder="Notification title"
        placeholderTextColor="#666"
      />

      <Text style={styles.label}>Message</Text>
      <TextInput
        style={styles.textArea}
        value={message}
        onChangeText={setMessage}
        multiline
        numberOfLines={4}
        placeholder="Notification message"
        placeholderTextColor="#666"
      />

      <Pressable 
        style={[styles.button, loading && styles.buttonDisabled]}
        onPress={handleSend}
        disabled={loading}
      >
        <Ionicons name="send" size={20} color="#fff" />
        <Text style={styles.buttonText}>{loading ? 'Sending...' : 'Send to All Users'}</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0a0a',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#333',
  },
  backButton: {
    padding: 8,
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FF6B00',
  },
  tabsContainer: {
    borderBottomWidth: 1,
    borderBottomColor: '#333',
  },
  tab: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    gap: 8,
  },
  tabActive: {
    borderBottomWidth: 2,
    borderBottomColor: '#FF6B00',
  },
  tabText: {
    color: '#666',
    fontSize: 14,
    fontWeight: '600',
  },
  tabTextActive: {
    color: '#FF6B00',
  },
  content: {
    padding: 16,
  },
  section: {
    gap: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  label: {
    fontSize: 14,
    color: '#888',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#1a1a1a',
    borderWidth: 1,
    borderColor: '#333',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
  },
  textArea: {
    backgroundColor: '#1a1a1a',
    borderWidth: 1,
    borderColor: '#333',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
    minHeight: 100,
    textAlignVertical: 'top',
  },
  button: {
    backgroundColor: '#FF6B00',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 8,
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  toggleContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#333',
  },
  toggle: {
    width: 60,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#333',
    justifyContent: 'center',
    padding: 2,
  },
  toggleActive: {
    backgroundColor: '#FF6B00',
  },
  toggleThumb: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: '#fff',
  },
  toggleThumbActive: {
    alignSelf: 'flex-end',
  },
  card: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#333',
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  cardText: {
    fontSize: 14,
    color: '#aaa',
    marginBottom: 4,
  },
  badge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
    marginTop: 8,
    fontSize: 12,
    fontWeight: 'bold',
  },
  badgeActive: {
    backgroundColor: 'rgba(0, 255, 0, 0.2)',
    color: '#00FF00',
  },
  badgeInactive: {
    backgroundColor: 'rgba(255, 0, 0, 0.2)',
    color: '#FF3B30',
  },
  badgeAdmin: {
    backgroundColor: 'rgba(255, 107, 0, 0.2)',
    color: '#FF6B00',
  },
  badgeUser: {
    backgroundColor: 'rgba(100, 100, 100, 0.2)',
    color: '#888',
  },
  infoText: {
    color: '#888',
    fontSize: 14,
    lineHeight: 20,
  },
});
