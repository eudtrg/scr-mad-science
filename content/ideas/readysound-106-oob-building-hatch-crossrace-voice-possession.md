# 저그 알에서 부화해 타종족 목소리로 말하는 건물

> 건설 이미지가 0인 건물 번호를 라바 대기열에 넣고 변태 오더를 걸면, 사운드 표를 건드리지 않아도 건물 완성 시 준비 음성 표 끝을 넘어 선택 음성 표를 읽는다. 부화한 건물이 자기 초상화로 발키리·울트라·케리건·아비터·간트리서·스캔티드·저글링 목소리를 낸다.

![시연 영상](result/video.mp4)

## 영상 설명
사막 무대에서 화면 밖 해처리가 만든 원판 라바를 무대로 옮겨 저그 알로 변태시킨다. 사운드 표와 초상화 표는 한 바이트도 수정하지 않는다. 하단 HUD는 방금 부화한 건물 이름, 건물 기본 초상화, 실제로 재생된 타종족 음성, 전투 모드의 쓰러진 적 수를 표시한다.

- `[H]` **알다리스 3연속 빙의**: 저그 알 세 개가 차례로 깨어나며 프로토스 포지(`166`), 파일런(`156`), 옵저버토리(`159`)가 부화한다. 세 건물 모두 알다리스 초상화로 말하면서 각각 발키리·울트라리스크·감염된 케리건 목소리가 터져 나온다.
- `[J]` **타종족 특수 건물 3종**: 알에서 저그 비컨(`194`), 사이오닉 분열기(`190`), 초월체 번데기(`201`)가 부화한다. 초월체 초상화가 아비터와 스캔티드 목소리로, 테란 부관 초상화가 간트리서 목소리로 말한다.
- `[K]` **포토캐논 실전 부화**: 살아 있는 파일런 옆에서 알 두 개가 포토캐논(`162`)으로 깨어나며 알다리스 초상화로 저글링 목소리를 낸 뒤, 곧바로 몰려오는 적 저글링 3기와 마린 2기를 맞는 전투에서 적 다섯 기가 모두 쓰러진다.
- `[L]` **다시 보기**: 현재 모드의 알 부화 장면을 처음부터 다시 재생한다.

## 개념
```
 엔진 내부 메모리 배치 (준비 음성 표 106칸 × 2B = 212B, 4바이트 간격 뒤 선택 음성 표 시작)
   [ Units.dat - "Ready" Sound (0..105) ][ 4B 간격 (106..107) ][ Units.dat - "What" Sound Start (0..227) ]
                                                                 ▲
 ① 라바 대기열에 건물 번호 bid(108..227, 건설 이미지 0) 삽입     │
    Order 42 (Unit Morph) 시작 ─▶ 알 부화 ─▶ 건설 이미지 0이라 후속 Order 41 생략
 ② 완성 시 준비 음성 조회: ready_sound[bid] (상한 < 106 검사 없음) ┘
    ─▶ what_sound_start[bid - 108] 선택 음성 재생 + 건물 자신의 말하는 초상화·미니맵 핑 요청
```

### ① 준비 음성 표 경계 초과 — `bid - 108` 자리의 선택 음성을 읽는다
→ 개념 카드: [생산 대기열](../../concepts/build-queue.md) · [현재 오더](../../concepts/current-order.md)

유닛이 알에서 부화해 완성될 때 엔진은 [Units.dat - "Ready" Sound](ref:eud-661fc0) 표에서 완성 음성을 읽는다. 이 표는 원래 유닛 `0..105`번용 106칸(212바이트)뿐이지만, 엔진 내부 메모리에서는 **4바이트 간격(106·107번 자리)을 두고 바로 뒤에 [Units.dat - "What" Sound Start](ref:eud-65ffb0) 표가 이어진다**(총 간격 216바이트 = 108칸).
- 완성 음성 조회 루틴이 `bid < 106` 검사를 하지 않으므로, 로컬 소유 및 음성 허용 조건을 만족하는 `108..227`번 건물이 알에서 완성되면 `ready_sound[bid]`가 그대로 `what_sound_start[bid - 108]`의 선택 음성을 읽어 재생한다.
- 동시에 말하는 초상화는 건물의 원래 [Units.dat - Portrait](ref:eud-662f88)(`60` `PAdvisor`, `38` `ZAdvisor`, `17` `TAdvisor`)을 요청하고 [Last Event Position](ref:game-c44) 미니맵 핑도 함께 찍힌다.
- 시연의 일곱 건물이 읽어 들이는 원판 `bid - 108` 선택 음성은 다음과 같다: 포지(`166` → 발키리 `58`, [Terran\FRIGATE\TVkWht00.WAV](ref:dat-sfxdata-1031)), 파일런(`156` → 토라스크·울트라 `48`, [Zerg\Ultra\ZUlWht03.WAV](ref:dat-sfxdata-886)), 옵저버토리(`159` → 감염된 케리건 `51`, [Zerg\ZERGKERRI\UKiWht00.wav](ref:dat-sfxdata-959)), 저그 비컨(`194` → 다니모스·아비터 `86`, [Protoss\ARBITER\PAbWht00.WAV](ref:dat-sfxdata-559)), 사이오닉 분열기(`190` → 간트리서 `82`, [Protoss\GANTRITHOR\UTCWht00.WAV](ref:dat-sfxdata-707)), 초월체 번데기(`201` → 스캔티드 `93`, [Misc\CRITTERS\ScWht01.wav](ref:dat-sfxdata-972)), 포토캐논(`162` → 디바우링 원·저글링 `54`, [Zerg\Zergling\ZZeWht00.WAV](ref:dat-sfxdata-901)).

```eps
const UID_LARVA        = 35;
const ORDER_UNIT_MORPH = 42;
const U_CONSTR_IMAGE   = 0x6610B0; // Units.dat - Construction Animation

function morphLarvaToBuilding(u, bid) {
    if (!isAlive(u) || wread(u + 0x64) != UID_LARVA) return 0;
    if (bid < 108 || bid >= 228) return 0;
    if (dwread(U_CONSTR_IMAGE + bid * 4) != 0) return 0; // 건설 이미지 0인 건물만 허용
    wwrite(u + 0x98, bid);         // Build Queue 1
    bwrite(u + 0xA4, 0);           // Build Queue Slot = 0
    bwrite(u + 0x4E, 0);           // Main Order State = 0
    bwrite(u + 0x4D, ORDER_UNIT_MORPH); // 오더 42(Unit Morph) 진입
    return 1;
}
```

### ② 건설 이미지 0 조건과 오더 42 — 후속 오더 41을 건너뛰고 완성한다
라바의 [Build Queue 1](ref:cunit-98)에 목표 건물 번호를 넣고 [Build Queue Slot](ref:cunit-a4)을 `0`으로 맞춘 뒤 [Unit Morph](ref:dat-orders-42)(오더 `42`)를 시작한다. 알이 된 뒤 [Remaining Build Time](ref:cunit-ac)을 조절해 부화 박자를 맞춘다.
- 알 부화가 끝날 때 엔진은 대상 건물의 [Units.dat - Construction Animation](ref:eud-6610b0)을 확인해 `0`이 아니면 후속 [Zerg Birth](ref:dat-orders-41)(오더 `41`) 경로로 넘긴다.
- 시연에서 고른 일곱 건물은 모두 건설 이미지와 소비 보급량이 `0`이므로 후속 오더 `41`을 건너뛰고 완성된 실전 건물로 깨어나며 준비 음성 조회까지 깔끔하게 실행된다.

## 주의 사항
- **건물 번호 `108..227` 중 건설 이미지가 `0`인 종류만 안전하게 부화한다.** `106`·`107`번은 두 표 사이의 4바이트 간격 영역에 걸리고, 건설 이미지가 `0`이 아닌 건물은 후속 오더 `41` 건설 애니메이션 경로를 타므로 `isSafeBuildingTarget()`으로 미리 거른다.
- **준비 음성은 로컬 소유자이며 대사 음소거가 꺼져 있을 때 재생된다.** 자신의 소유가 아닌 알이 부화하거나 유닛 음성이 꺼져 있으면 선택 음성 조회가 생략된다.
- **DAT 표는 한 바이트도 수정하지 않는다.** 모든 변태는 살아 있는 라바의 대기열과 오더 칸만 바꾸며, 두 음성 표의 EUD 논리 주소(`0x661FC0`과 `0x65FFB0`)는 서로 떨어져 있어도 엔진 내부 배치에 의해 자동으로 경계 초과가 일어난다.
- **멀티플레이에서는 라바 변태를 동기 구간에서 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 입력은 [Virtual Key Array](ref:eud-596a18)에서 로컬 키를 읽고 빈 [Player Alliances](ref:game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
