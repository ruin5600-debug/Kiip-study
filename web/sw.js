/* 한국어·KIIP 공부방 — 오프라인 캐싱 Service Worker
 * ─────────────────────────────────────────────────────────────
 * 전략: stale-while-revalidate (캐시 우선 응답 + 백그라운드 갱신)
 *  - 인터넷이 끊겨도 앱 화면과 단어 일러스트까지 오프라인에서 학습 가능
 *  - 같은 출처(정적 파일)만 다루며, 앱 자체는 외부 서버로 아무것도 보내지 않음
 *  - 웹 자산을 새로 배포할 때는 _work/build_web.py를 다시 실행해
 *    CACHE_VERSION과 PRECACHE 목록을 갱신하세요 (수동 수정 시 버전만 올려도 됨)
 *  - Capacitor 네이티브 앱에서는 index.html이 등록을 건너뜀
 */
var CACHE_VERSION = 'kiip-study-v8.2.0-preview-25b5a185';
var PRECACHE = [
  './',
  './index.html',
  './manifest.json',
  './icon_192.png',
  './icon_512.png',
  './apple_touch_icon_180.png',
  './assets/angry.webp',
  './assets/bandage.webp',
  './assets/bank.webp',
  './assets/bed.webp',
  './assets/bicycle.webp',
  './assets/bread.webp',
  './assets/bus.webp',
  './assets/card.webp',
  './assets/chair.webp',
  './assets/clock.webp',
  './assets/coffee.webp',
  './assets/community-center.webp',
  './assets/company.webp',
  './assets/computer.webp',
  './assets/desk.webp',
  './assets/doctor.webp',
  './assets/egg.webp',
  './assets/family.webp',
  './assets/fish.webp',
  './assets/fridge.webp',
  './assets/fruit.webp',
  './assets/greeting.webp',
  './assets/happy.webp',
  './assets/hospital.webp',
  './assets/house.webp',
  './assets/hungry.webp',
  './assets/key.webp',
  './assets/kimchi.webp',
  './assets/love.webp',
  './assets/market.webp',
  './assets/mart.webp',
  './assets/meat.webp',
  './assets/medicine.webp',
  './assets/milk.webp',
  './assets/money.webp',
  './assets/morning.webp',
  './assets/nurse.webp',
  './assets/passport.webp',
  './assets/pharmacy.webp',
  './assets/phone.webp',
  './assets/post-office.webp',
  './assets/ramyeon.webp',
  './assets/receipt.webp',
  './assets/rice.webp',
  './assets/sad.webp',
  './assets/shopping-bag.webp',
  './assets/sofa.webp',
  './assets/sorry.webp',
  './assets/soup.webp',
  './assets/subway.webp',
  './assets/syringe.webp',
  './assets/taxi.webp',
  './assets/thanks.webp',
  './assets/tired.webp',
  './assets/toilet.webp',
  './assets/toothbrush.webp',
  './assets/traffic-light.webp',
  './assets/train.webp',
  './assets/tv.webp',
  './assets/vacuum.webp',
  './assets/wallet.webp',
  './assets/wardrobe.webp',
  './assets/washing-machine.webp',
  './assets/water.webp'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE_VERSION).then(function (cache) {
      return cache.addAll(PRECACHE);
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        /* v8.1: 이 앱(kiip-study- 접두사)의 옛 캐시만 지운다.
           같은 출처(ruin5600-debug.github.io)의 다른 앱 캐시는 건드리지 않는다. */
        if (key !== CACHE_VERSION && key.indexOf('kiip-study-') === 0) return caches.delete(key);
        return null;
      }));
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener('fetch', function (event) {
  var req = event.request;
  if (req.method !== 'GET') return;

  var url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return; // 외부 요청은 건드리지 않음

  // 네트워크 갱신 시도(성공하면 캐시에 저장). 실패해도 조용히 무시.
  var networkUpdate = fetch(req).then(function (res) {
    if (res && res.ok && (res.type === 'basic' || res.type === 'default')) {
      var copy = res.clone();
      return caches.open(CACHE_VERSION).then(function (cache) {
        return cache.put(req, copy);
      }).then(function () { return res; });
    }
    return res;
  }).catch(function () { return null; });

  // waitUntil은 동기적으로 등록
  event.waitUntil(networkUpdate.then(function () {}, function () {}));

  event.respondWith((async function () {
    var cache = await caches.open(CACHE_VERSION);
    var cached = await cache.match(req, { ignoreSearch: true });
    if (cached) return cached;

    var fresh = await networkUpdate;
    if (fresh && fresh.ok) return fresh;

    // 오프라인 상태에서 페이지 이동 요청 → 캐시된 앱 셸 반환
    if (req.mode === 'navigate') {
      var shell = await cache.match('./index.html');
      if (shell) return shell;
    }
    return new Response('오프라인 상태입니다. 앱을 한 번 연 뒤에는 인터넷 없이도 사용할 수 있어요.', {
      status: 503,
      headers: { 'Content-Type': 'text/plain; charset=utf-8' }
    });
  })());
});
