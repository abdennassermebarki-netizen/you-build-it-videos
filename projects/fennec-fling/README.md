# Fennec Fling

A 3D slingshot game. The same code runs on the web and as an Android app.

| File | What it holds |
|---|---|
| `levels.js` | The 24 forts, their foxes and the coins |
| `sim.js` | Physics and rules, no drawing |
| `game.js` | The 3D scene, screens, input and camera |
| `text.js` | All words in English, French and Darija |
| `sound.js` | Music and effects, made in code |
| `app/` | The Android app (Capacitor), ads, icon and store texts |
| `tools/balance.mjs` | Plays the levels by itself to measure how hard they are |

`npm install` in `app/` first. To use the balance tool, also link its libraries: `ln -s app/node_modules node_modules`.

## Build the Android app
Needs Node 24, Java 21 and the Android SDK.
```
cd app && npm install && npm run sync
cd android && ./gradlew assembleDebug     # a test app for your phone
./gradlew bundleRelease                   # the .aab file for the Play Store
```

## Before you release
1. **Signing key.** Make it once and back it up somewhere safe; never put it on GitHub. In `app/android`:
   `keytool -genkeypair -v -keystore release.jks -alias fennec -keyalg RSA -keysize 2048 -validity 10000`
   then create `keystore.properties` there with `storeFile=release.jks`, `storePassword=`, `keyAlias=fennec`, `keyPassword=`.
2. **Ads.** `app/ads.json` holds Google's test ids, which earn nothing. Replace all three with your own from AdMob. Never tap your own live ads: it can get the account closed.
3. **App id.** `com.fennecfling.game` can never change after the first upload.
4. **Privacy policy.** Fill in the date and contact in `app/store/privacy.html` and host it at a public address.
5. **Play Console answers.** Contains ads: yes. Target age: 13 and over (younger brings the stricter Families rules). Data safety: declare what AdMob collects.
6. **Each update** needs a higher `versionCode` in `app/android/app/build.gradle`.

## Where ads appear
Players choose to watch for: one more fox after a loss, double coins after a win, or free coins in the shop. A full-screen ad can appear between levels, only from level 6, after at least three wins and three minutes.
