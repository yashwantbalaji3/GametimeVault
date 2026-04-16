# GametimeVault mobile

Placeholder for the React Native scanner. The phone is the right place
for the scan experience — this directory will hold:

- `expo` app shell with a dedicated capture screen for front + back
- Stack-feed mode for bulk ingest
- Offline queue that syncs when connectivity returns
- Shared TypeScript types with `frontend/lib/types.ts` (same API)

Until then, the web app at `/scan` accepts image uploads from any
device, including mobile browsers using the native camera.

## Planned stack

- Expo (managed workflow) + EAS Build
- `react-native-vision-camera` for high-FPS capture + frame processing
- `react-native-fast-image` for offline thumbnail cache
- SQLite (via `expo-sqlite`) for offline scan queue
- Shared API client in `lib/api.ts`
