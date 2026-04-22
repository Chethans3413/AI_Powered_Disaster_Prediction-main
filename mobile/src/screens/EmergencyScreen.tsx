import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  Alert,
  ActivityIndicator,
} from 'react-native';
import BLEMeshService, { MeshMessage } from '../services/BLEMeshService';

const EmergencyScreen: React.FC = () => {
  const [isConnected, setIsConnected] = useState(false);
  const [deviceCount, setDeviceCount] = useState(0);
  const [messages, setMessages] = useState<MeshMessage[]>([]);
  const [isInitializing, setIsInitializing] = useState(false);

  useEffect(() => {
    initializeBLE();

    return () => {
      BLEMeshService.cleanup();
    };
  }, []);

  const initializeBLE = async () => {
    try {
      setIsInitializing(true);
      await BLEMeshService.initialize();
      
      BLEMeshService.setMessageCallback((message: MeshMessage) => {
        setMessages(prev => [message, ...prev].slice(0, 20));
        showMessageAlert(message);
      });

      await BLEMeshService.startScanning();
      setIsConnected(true);

      // Update device count every 5 seconds
      const interval = setInterval(() => {
        const count = BLEMeshService.getConnectedDevicesCount();
        setDeviceCount(count);
      }, 5000);

      return () => clearInterval(interval);
    } catch (error) {
      Alert.alert('Error', `Failed to initialize BLE: ${error}`);
    } finally {
      setIsInitializing(false);
    }
  };

  const showMessageAlert = (message: MeshMessage) => {
    if (message.type === 'emergency') {
      Alert.alert(
        '🚨 Emergency Alert',
        `${message.payload.emergencyType} reported nearby!`,
        [{ text: 'OK' }]
      );
    }
  };

  const sendEmergency = async (type: string) => {
    try {
      await BLEMeshService.sendEmergency(type);
      Alert.alert('Success', `${type} alert broadcasted to nearby devices`);
    } catch (error) {
      Alert.alert('Error', `Failed to send emergency: ${error}`);
    }
  };

  const emergencyButtons = [
    { type: 'Earthquake', color: '#8B4513', icon: '🌊' },
    { type: 'Fire', color: '#ff5722', icon: '🔥' },
    { type: 'Flood', color: '#2196f3', icon: '💧' },
    { type: 'Hurricane', color: '#9e9e9e', icon: '🌪️' },
    { type: 'Medical', color: '#f44336', icon: '🏥' },
    { type: 'Help Needed', color: '#ff9800', icon: '🆘' },
  ];

  if (isInitializing) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#d32f2f" />
        <Text style={styles.loadingText}>Initializing BLE Mesh...</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>Disaster Alert Mesh</Text>
        <View style={styles.statusContainer}>
          <View style={[styles.statusDot, { backgroundColor: isConnected ? '#4caf50' : '#f44336' }]} />
          <Text style={styles.statusText}>
            {isConnected ? 'Connected' : 'Disconnected'}
          </Text>
        </View>
        <Text style={styles.deviceCount}>
          📱 {deviceCount} devices in mesh network
        </Text>
      </View>

      {/* Emergency Buttons */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Report Emergency</Text>
        <View style={styles.buttonGrid}>
          {emergencyButtons.map((button, index) => (
            <TouchableOpacity
              key={index}
              style={[styles.emergencyButton, { backgroundColor: button.color }]}
              onPress={() => sendEmergency(button.type)}
            >
              <Text style={styles.emergencyIcon}>{button.icon}</Text>
              <Text style={styles.emergencyText}>{button.type}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      {/* Recent Messages */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Recent Alerts ({messages.length})</Text>
        {messages.length === 0 ? (
          <View style={styles.emptyState}>
            <Text style={styles.emptyText}>No alerts yet</Text>
            <Text style={styles.emptySubtext}>
              When nearby devices report emergencies, they will appear here
            </Text>
          </View>
        ) : (
          messages.map((msg, index) => (
            <View key={index} style={styles.messageCard}>
              <View style={styles.messageHeader}>
                <Text style={styles.messageType}>
                  {msg.payload.emergencyType || msg.type}
                </Text>
                <Text style={styles.messageTime}>
                  {new Date(msg.timestamp).toLocaleTimeString()}
                </Text>
              </View>
              <Text style={styles.messageText}>{msg.payload.message}</Text>
              <View style={styles.messageFooter}>
                <Text style={styles.messageDetail}>TTL: {msg.ttl}</Text>
                <Text style={styles.messageDetail}>Priority: {msg.priority}</Text>
              </View>
            </View>
          ))
        )}
      </View>

      {/* Info */}
      <View style={styles.infoBox}>
        <Text style={styles.infoTitle}>📡 How It Works</Text>
        <Text style={styles.infoText}>
          • This app uses Bluetooth mesh networking{'\n'}
          • Messages hop from phone to phone (up to 10 hops){'\n'}
          • Works completely offline{'\n'}
          • Range: ~50m per device, 500m total{'\n'}
          • Keep Bluetooth enabled for best results
        </Text>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f5f5f5',
  },
  loadingText: {
    marginTop: 16,
    fontSize: 16,
    color: '#666',
  },
  header: {
    backgroundColor: '#d32f2f',
    padding: 20,
    paddingTop: 30,
    borderBottomLeftRadius: 20,
    borderBottomRightRadius: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 10,
  },
  statusContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 5,
  },
  statusDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    marginRight: 8,
  },
  statusText: {
    color: '#fff',
    fontSize: 14,
  },
  deviceCount: {
    color: '#fff',
    fontSize: 14,
    opacity: 0.9,
  },
  section: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 12,
  },
  buttonGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  emergencyButton: {
    width: '48%',
    aspectRatio: 1,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 12,
    elevation: 3,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
  },
  emergencyIcon: {
    fontSize: 40,
    marginBottom: 8,
  },
  emergencyText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  messageCard: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 12,
    marginBottom: 8,
    elevation: 2,
  },
  messageHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 6,
  },
  messageType: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#d32f2f',
  },
  messageTime: {
    fontSize: 12,
    color: '#999',
  },
  messageText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 6,
  },
  messageFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  messageDetail: {
    fontSize: 12,
    color: '#999',
  },
  emptyState: {
    padding: 32,
    alignItems: 'center',
  },
  emptyText: {
    fontSize: 16,
    color: '#999',
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#bbb',
    textAlign: 'center',
  },
  infoBox: {
    margin: 16,
    padding: 16,
    backgroundColor: '#e3f2fd',
    borderRadius: 8,
    borderLeftWidth: 4,
    borderLeftColor: '#2196f3',
  },
  infoTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1976d2',
    marginBottom: 8,
  },
  infoText: {
    fontSize: 14,
    color: '#555',
    lineHeight: 22,
  },
});

export default EmergencyScreen;
