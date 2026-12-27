import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.dialoguestudio.app',
  appName: 'Dialogue Studio',
  webDir: 'dist',
  server: {
    // The backend is plain HTTP on the LAN; Android blocks cleartext by default.
    cleartext: true,
  },
};

export default config;
