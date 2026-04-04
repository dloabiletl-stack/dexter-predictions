#!/bin/bash

echo "🚀 Dexter Predictions - Android APK Builder"
echo "==========================================="
echo ""

# Check if logged in
if ! eas whoami &> /dev/null; then
    echo "📝 You need to login to Expo first..."
    echo "Run: eas login"
    echo ""
    exit 1
fi

echo "✅ Logged in to Expo"
echo ""

# Check if project is configured
if ! eas project:info &> /dev/null; then
    echo "🔧 Configuring EAS project..."
    eas build:configure
    echo ""
fi

echo "🏗️ Starting Android APK build..."
echo ""
echo "Choose build profile:"
echo "  1) Production (recommended for distribution)"
echo "  2) Preview (for testing)"
read -p "Enter choice (1 or 2): " choice

if [ "$choice" == "1" ]; then
    echo ""
    echo "Building PRODUCTION APK..."
    eas build --platform android --profile production
elif [ "$choice" == "2" ]; then
    echo ""
    echo "Building PREVIEW APK..."
    eas build --platform android --profile preview
else
    echo "Invalid choice. Exiting."
    exit 1
fi

echo ""
echo "✅ Build submitted!"
echo ""
echo "📊 Track build progress:"
echo "   https://expo.dev/accounts/YOUR_ACCOUNT/projects/dexter-predictions/builds"
echo ""
echo "💡 You'll receive an email when the build completes"
echo "📦 Download link will be displayed above and emailed to you"
echo ""
