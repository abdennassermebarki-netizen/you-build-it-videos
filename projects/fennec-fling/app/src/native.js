// Android only: ads with consent, vibration and the back button. The web version of the game never loads this.
import { registerPlugin } from '@capacitor/core';
import ADS from './ads.js';
const AdMob = registerPlugin('AdMob'), Haptics = registerPlugin('Haptics'), App = registerPlugin('App');
let allowed = false, rewardReady = false, interReady = false, wait = 0;
const later = (f) => setTimeout(f, Math.min(60000, 5000 * 2 ** wait++));
const loadReward = async () => { rewardReady = false; try { await AdMob.prepareRewardVideoAd({ adId: ADS.rewarded }); rewardReady = true; wait = 0; } catch { later(loadReward); } };
const loadInter = async () => { interReady = false; try { await AdMob.prepareInterstitial({ adId: ADS.interstitial }); interReady = true; } catch { setTimeout(loadInter, 60000); } };
async function start() {
  let info = await AdMob.requestConsentInfo(); if (info.isConsentFormAvailable && info.status === 'REQUIRED') info = await AdMob.showConsentForm(); // asked where the law requires it
  if (info.privacyOptionsRequirementStatus === 'REQUIRED') window.Native.privacy = () => AdMob.showPrivacyOptionsForm();
  if (!info.canRequestAds) return; await AdMob.initialize({ maxAdContentRating: 'General' }); allowed = true; loadReward(); loadInter();
}
// resolves once the ad has closed; true only if the reward was really earned
const run = async (events, showAd) => { let earned = false, done; const closed = new Promise((r) => (done = r)), subs = []; for (const [name, f] of events) subs.push(await AdMob.addListener(name, f(() => (earned = true), () => done()))); try { showAd().catch(() => done()); await closed; } finally { subs.forEach((s) => s.remove()); } return earned; };
window.Native = {
  ready: () => allowed && rewardReady,
  async rewarded() { if (!rewardReady) return false; const ok = await run([['onRewardedVideoAdReward', (yes) => yes], ['onRewardedVideoAdDismissed', (_, end) => () => setTimeout(end, 150)], ['onRewardedVideoAdFailedToShow', (_, end) => end]], () => AdMob.showRewardVideoAd()); loadReward(); return ok; },
  async interstitial() { if (!interReady) return; await run([['interstitialAdDismissed', (_, end) => end], ['interstitialAdFailedToShow', (_, end) => end]], () => AdMob.showInterstitial()); loadInter(); },
  buzz: (k) => { Haptics.impact({ style: k.toUpperCase() }).catch(() => {}); },
};
App.addListener('backButton', () => { if (!window.game?.back()) App.exitApp(); });
start().catch(() => {});
