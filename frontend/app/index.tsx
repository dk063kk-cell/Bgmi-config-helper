import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ActivityIndicator, Modal, ScrollView, Pressable } from 'react-native';
import { useRouter } from 'expo-router';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';
import Constants from 'expo-constants';

const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;

export default function Index() {
  const { user, isLoading } = useAuth();
  const router = useRouter();
  const [popup, setPopup] = useState<{ enabled: boolean; message: string } | null>(null);
  const [loadingPopup, setLoadingPopup] = useState(true);

  useEffect(() => {
    checkSystemPopup();
  }, []);

  useEffect(() => {
    if (!isLoading && !loadingPopup) {
      if (!popup?.enabled) {
        if (user) {
          router.replace('/(tabs)/home');
        } else {
          router.replace('/auth/login');
        }
      }
    }
  }, [user, isLoading, popup, loadingPopup]);

  const checkSystemPopup = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/system-popup`);
      setPopup(response.data);
    } catch (error) {
      console.error('Error fetching popup:', error);
      setPopup({ enabled: false, message: '' });
    } finally {
      setLoadingPopup(false);
    }
  };

  if (isLoading || loadingPopup) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#FF6B00" />
        <Text style={styles.loadingText}>Loading...</Text>
      </View>
    );
  }

  if (popup?.enabled) {
    return (
      <Modal visible={true} animationType="fade" transparent={false}>
        <View style={styles.popupContainer}>
          <ScrollView contentContainerStyle={styles.popupContent}>
            <Text style={styles.popupTitle}>⚠️ IMPORTANT NOTICE</Text>
            <View style={styles.popupDivider} />
            <Text style={styles.popupMessage}>{popup.message}</Text>
            <View style={styles.popupFooter}>
              <Text style={styles.popupFooterText}>This notice is managed by admin</Text>
            </View>
          </ScrollView>
        </View>
      </Modal>
    );
  }

  return (
    <View style={styles.loadingContainer}>
      <ActivityIndicator size="large" color="#FF6B00" />
    </View>
  );
}

const styles = StyleSheet.create({
  loadingContainer: {
    flex: 1,
    backgroundColor: '#0a0a0a',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: '#fff',
    marginTop: 16,
    fontSize: 16,
  },
  popupContainer: {
    flex: 1,
    backgroundColor: '#0a0a0a',
    justifyContent: 'center',
    padding: 24,
  },
  popupContent: {
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    padding: 24,
    borderWidth: 2,
    borderColor: '#FF6B00',
  },
  popupTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#FF6B00',
    textAlign: 'center',
    marginBottom: 16,
  },
  popupDivider: {
    height: 2,
    backgroundColor: '#FF6B00',
    marginBottom: 24,
  },
  popupMessage: {
    fontSize: 16,
    color: '#fff',
    lineHeight: 24,
    textAlign: 'center',
  },
  popupFooter: {
    marginTop: 32,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#333',
  },
  popupFooterText: {
    color: '#888',
    textAlign: 'center',
    fontSize: 14,
  },
});