import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, Pressable, Alert, ActivityIndicator, Linking } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useAuth } from '../../contexts/AuthContext';
import { Ionicons } from '@expo/vector-icons';
import YoutubePlayer from 'react-native-youtube-iframe';
import * as FileSystem from 'expo-file-system';
import axios from 'axios';
import Constants from 'expo-constants';

const BACKEND_URL = Constants.expoConfig?.extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL;

interface Config {
  _id: string;
  name: string;
  version: string;
  description: string;
  price: number;
  youtube_url: string;
  tutorial_url: string;
  download_url: string;
  safety_status: string;
  purchased: boolean;
}

export default function ConfigDetail() {
  const { id } = useLocalSearchParams();
  const [config, setConfig] = useState<Config | null>(null);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);
  const { token, refreshUser } = useAuth();
  const router = useRouter();

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/configs/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setConfig(response.data);
    } catch (error) {
      console.error('Error loading config:', error);
      Alert.alert('Error', 'Failed to load config details');
      router.back();
    } finally {
      setLoading(false);
    }
  };

  const extractYoutubeId = (url: string) => {
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|&v=)([^#&?]*).*/;
    const match = url.match(regExp);
    return (match && match[2].length === 11) ? match[2] : null;
  };

  const handlePurchase = async () => {
    Alert.alert(
      'Purchase Config',
      `This will deduct ${config?.price} credits from your wallet.`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Purchase',
          onPress: async () => {
            try {
              await axios.post(
                `${BACKEND_URL}/api/configs/purchase`,
                { config_id: id },
                { headers: { Authorization: `Bearer ${token}` } }
              );
              Alert.alert('Success', 'Config purchased successfully!');
              await refreshUser();
              await loadConfig();
            } catch (error: any) {
              Alert.alert('Error', error.response?.data?.detail || 'Purchase failed');
            }
          }
        }
      ]
    );
  };

  const handleDownload = async () => {
    if (!config?.download_url) {
      Alert.alert('Error', 'Download URL not available');
      return;
    }

    setDownloading(true);
    try {
      const filename = config.name.replace(/[^a-z0-9]/gi, '_') + '_v' + config.version + '.txt';
      const fileUri = FileSystem.documentDirectory + filename;

      const downloadResumable = FileSystem.createDownloadResumable(
        config.download_url,
        fileUri
      );

      const result = await downloadResumable.downloadAsync();
      
      if (result) {
        Alert.alert(
          'Download Complete',
          `File saved to: ${result.uri}\n\nYou can find it in your device's Files app.`,
          [
            { text: 'OK' }
          ]
        );
      }
    } catch (error) {
      console.error('Download error:', error);
      Alert.alert('Download Failed', 'Please try again');
    } finally {
      setDownloading(false);
    }
  };

  const handleTutorial = () => {
    if (config?.tutorial_url) {
      Linking.openURL(config.tutorial_url);
    }
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#FF6B00" />
      </View>
    );
  }

  if (!config) {
    return null;
  }

  const youtubeId = extractYoutubeId(config.youtube_url);

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Pressable onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#fff" />
        </Pressable>
        <Text style={styles.headerTitle}>Config Details</Text>
        <View style={{ width: 40 }} />
      </View>

      <ScrollView contentContainerStyle={styles.scrollContent}>
        {youtubeId && (
          <View style={styles.videoContainer}>
            <YoutubePlayer
              height={220}
              play={false}
              videoId={youtubeId}
              webViewProps={{
                androidLayerType: 'hardware'
              }}
            />
          </View>
        )}

        <View style={styles.contentCard}>
          <View style={styles.titleContainer}>
            <Text style={styles.configName}>{config.name}</Text>
            <View style={[
              styles.statusBadge,
              config.safety_status === 'Tested & Safe' ? styles.statusSafe : styles.statusTesting
            ]}>
              <Text style={styles.statusText}>{config.safety_status}</Text>
            </View>
          </View>

          <Text style={styles.configVersion}>Version {config.version}</Text>

          <View style={styles.divider} />

          <Text style={styles.sectionTitle}>Description</Text>
          <Text style={styles.description}>{config.description}</Text>

          <View style={styles.divider} />

          <View style={styles.priceContainer}>
            <View>
              <Text style={styles.priceLabel}>Price</Text>
              <View style={styles.priceRow}>
                <Ionicons name="diamond" size={20} color="#FF6B00" />
                <Text style={styles.priceText}>{config.price} Credits</Text>
              </View>
            </View>
            {config.purchased && (
              <View style={styles.purchasedBadge}>
                <Ionicons name="checkmark-circle" size={24} color="#00FF00" />
                <Text style={styles.purchasedText}>Purchased</Text>
              </View>
            )}
          </View>

          {!config.purchased ? (
            <Pressable style={styles.purchaseButton} onPress={handlePurchase}>
              <Ionicons name="lock-closed" size={20} color="#fff" />
              <Text style={styles.purchaseButtonText}>Unlock with {config.price} Credits</Text>
            </Pressable>
          ) : (
            <>
              <Pressable 
                style={[styles.downloadButton, downloading && styles.buttonDisabled]} 
                onPress={handleDownload}
                disabled={downloading}
              >
                <Ionicons name="download" size={20} color="#fff" />
                <Text style={styles.downloadButtonText}>
                  {downloading ? 'Downloading...' : 'Download Config File'}
                </Text>
              </Pressable>

              <Pressable style={styles.tutorialButton} onPress={handleTutorial}>
                <Ionicons name="play-circle" size={20} color="#FF6B00" />
                <Text style={styles.tutorialButtonText}>Watch Tutorial</Text>
              </Pressable>
            </>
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
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  scrollContent: {
    paddingBottom: 24,
  },
  videoContainer: {
    backgroundColor: '#000',
    marginBottom: 16,
  },
  contentCard: {
    padding: 20,
  },
  titleContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  configName: {
    flex: 1,
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginRight: 12,
  },
  statusBadge: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  statusSafe: {
    backgroundColor: 'rgba(0, 255, 0, 0.2)',
  },
  statusTesting: {
    backgroundColor: 'rgba(255, 165, 0, 0.2)',
  },
  statusText: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#fff',
  },
  configVersion: {
    fontSize: 14,
    color: '#888',
    marginBottom: 16,
  },
  divider: {
    height: 1,
    backgroundColor: '#333',
    marginVertical: 16,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#FF6B00',
    marginBottom: 8,
  },
  description: {
    fontSize: 14,
    color: '#aaa',
    lineHeight: 22,
  },
  priceContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  priceLabel: {
    fontSize: 14,
    color: '#888',
    marginBottom: 4,
  },
  priceRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  priceText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FF6B00',
  },
  purchasedBadge: {
    alignItems: 'center',
  },
  purchasedText: {
    fontSize: 12,
    color: '#00FF00',
    fontWeight: 'bold',
    marginTop: 4,
  },
  purchaseButton: {
    backgroundColor: '#FF6B00',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 8,
  },
  purchaseButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  downloadButton: {
    backgroundColor: '#00AA00',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 8,
    marginBottom: 12,
  },
  downloadButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  tutorialButton: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 8,
    borderWidth: 1,
    borderColor: '#FF6B00',
  },
  tutorialButtonText: {
    color: '#FF6B00',
    fontSize: 16,
    fontWeight: 'bold',
  },
  buttonDisabled: {
    opacity: 0.5,
  },
});
