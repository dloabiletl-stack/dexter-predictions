#!/bin/bash

# Dexter Predictions - Android Build Script
# Run this to build your Android APK

echo "⚽ Dexter Predictions - Android APK Builder"
echo "=========================================="
echo ""

# Check if in correct directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: Please run this from /app/frontend directory"
    echo "Run: cd /app/frontend && ./android-build.sh"
    exit 1
fi

echo "📋 Build Configuration:"
echo "   Platform: Android"
echo "   Profile: Production"
echo "   Output: APK file"
echo "   Bundle ID: com.dexterpredictions.app"
echo ""

# Check if logged in
echo "🔐 Checking Expo authentication..."
if ! eas whoami &> /dev/null; then
    echo ""
    echo "⚠️  Not logged in to Expo"
    echo "Please run: eas login"
    echo ""
    echo "Don't have an Expo account?"
    echo "Sign up at: https://expo.dev/signup"
    echo ""
    exit 1
fi

EXPO_USER=$(eas whoami 2>/dev/null)
echo "✅ Logged in as: $EXPO_USER"
echo ""

# Start build
echo "🚀 Starting Android APK build..."
echo ""
echo "This will:"
echo "  1. Upload your code to Expo servers (1-2 min)"
echo "  2. Install dependencies (2-3 min)"
echo "  3. Compile Android app (5-7 min)"
echo "  4. Package APK (2-3 min)"
echo ""
echo "Total time: ~12-15 minutes"
echo ""
read -p "Press ENTER to start build..."

# Execute build
npx eas-cli@latest build --platform android --profile production

echo ""
echo "✨ Build submitted!"
echo ""
echo "📊 Track progress at:"
echo "   https://expo.dev"
echo ""
echo "📧 You'll receive an email when build completes"
echo ""
echo "💡 What to do next:"
echo "   1. Wait for build to complete (~15 min)"
echo "   2. Download the APK from the link provided"
echo "   3. Install on your Android device"
echo "   4. Share with users!"
echo ""
