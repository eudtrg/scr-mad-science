# 미사용 바이커 초상화와 아카이브 음성 5종

> 원판 유닛이 쓰지 않는 초상화 번호 61(nbiker)을 짐 레이너 벌처에 지정하면 F 00·T 00 표식이 찍힌 대기·발화 초상화가 뜬다. 캠페인 번호 0 상태에서 PlayWAV로 게임 설치 파일 속 음성 경로 5종을 직접 지정해 발화 초상화와 함께 재생한다.

![시연 영상](result/video.mp4)

## 영상 설명
전투 소음 없는 설원 무대에 아군 영웅·유닛 여섯 기(짐 레이너 벌처, 노라드 II, 오버로드, 아비터, 하이 템플러 2기)가 도열해 있다. 하단 HUD는 현재 초상화 모드와 재생 중인 다섯 개 음성 트랙 정보를 표시한다.

- `[H]` **원판 초상화(13)**: 선택한 짐 레이너 벌처가 원판 초상화 `13`을 띄우며 설원 활주로로 이동한다.
- `[J]` **미사용 초상화 61번 전환**: 짐 레이너 벌처의 초상화 번호를 `61`로 바꾼다. 우측 상단에 `F 00` 표식이 찍힌 저해상도 사이보그 대기 초상화(`nbiker\NBiFid0`)가 콘솔에 표시된다.
- `[K]` **숨은 아카이브 음성 5종 재생**: 초상화 `61`을 유지한 채 다섯 개 WAV 경로를 차례로 재생하며, 각 트랙의 길이에 맞춘 `TalkingPortrait(19, durationMs)`과 미니맵 핑, 해당 유닛의 설원 행진을 함께 돌린다. 트랙 재생 중에는 발화 초상화(`nbiker\NBiTlk0`, `T 00` 표식)가 나오고, 트랙 사이 0.35초 이상의 공백마다 대기 초상화로 돌아온다.
- `[L]` **초기화**: 초상화 번호를 원판 `13`으로 복원하고 무대 배치를 처음 상태로 되돌린다.

## 개념
```
 ① Units.dat - Portrait[19] (0x662FAE, 2B): 13(레이너) ─▶ 61 (nbiker)
    원판 228종 유닛 중 아무도 쓰지 않는 미사용 초상화 슬롯
    대기 영상: nbiker\NBiFid0 (F 00 표식) · 발화 영상: nbiker\NBiTlk0 (T 00 표식)
        │
 ② Campaign Index == 0 상태에서 PlayWAV로 설치 파일 내 정확한 sound\... 경로 직접 호출
    1) sound\terran\raynorv\urvdth00.wav   (1,960 ms)
    2) sound\terran\frigate\shoot2.wav     (1,190 ms)
    3) sound\zerg\overlord\zovpss01.wav    (1,560 ms)
    4) sound\protoss\arbiter\pabyes03.wav  (2,080 ms)
    5) sound\misc\ptesum00.wav             (2,840 ms)
        │
        ▼ 각 WAV 길이에 맞춰 TalkingPortrait(19, durationMs) + MinimapPing 동시 호출
 ③ 초상화 61의 발화(T 00) ↔ 대기(F 00) 전환과 아카이브 음성 5종 재생
```

### ① 미사용 초상화 61번 — 2바이트 교체로 불러내는 `nbiker` 슬롯
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)

[Units.dat - Portrait](ref:eud-662f88)에서 [Jim Raynor (Vulture)](ref:dat-units-19)의 2바이트 칸(`0x662FAE`)을 원판 `13`에서 `61`([nbiker\NBiFid0](ref:dat-portdata-61))로 바꾸면, 원판 유닛 228종 어느 곳에도 연결되지 않은 미사용 초상화가 열린다.
- `61`번 초상화의 대기 자료는 `nbiker\NBiFid0`, 발화 자료는 `nbiker\NBiTlk0`이며 구석에 `F 00`·`T 00` 디버그 번호가 찍혀 있다.
- [Portrait Refresh Flag](ref:eud-68ac74)(`0x68AC74`)에 `1`을 쓰면 초상화 갱신 검사를 요청한다. 단, 갱신 루틴은 DAT의 초상화 번호 자체가 아니라 선택된 대표 유닛([Player 1 Selection Group](ref:eud-6284e8))과 유닛 종류를 비교하므로, 같은 유닛을 계속 선택한 상태에서는 기존 영상 재평가 시점이나 명시적인 `TalkingPortrait` 호출 때 새 초상화가 반영된다.

```eps
const PORTRAIT_TBL     = 0x662F88; // Units.dat - Portrait (유닛당 2B)
const PORTRAIT_REFRESH = 0x68AC74; // Portrait Refresh Flag (쓰기 전용)
const UID_RAYNOR_V     = 19;       // Jim Raynor (Vulture), 원판 13
const PORTRAIT_NBIKER  = 61;       // 미사용 nbiker 초상화

function applyNbikerPortrait() {
    saveOriginal();
    wwrite(PORTRAIT_TBL + UID_RAYNOR_V * 2, PORTRAIT_NBIKER);
    bwrite(PORTRAIT_REFRESH, 1);
    return 1;
}

function fireVaultBroadcast(pingLoc, trackId, durationMs) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    TalkingPortrait(UID_RAYNOR_V, durationMs); // 트랙 길이에 맞춘 발화 요청
    MinimapPing(pingLoc);
    if (trackId == 1)      PlayWAV("sound\\terran\\raynorv\\urvdth00.wav");
    else if (trackId == 2) PlayWAV("sound\\terran\\frigate\\shoot2.wav");
    else if (trackId == 3) PlayWAV("sound\\zerg\\overlord\\zovpss01.wav");
    else if (trackId == 4) PlayWAV("sound\\protoss\\arbiter\\pabyes03.wav");
    else if (trackId == 5) PlayWAV("sound\\misc\\ptesum00.wav");
    setcurpl(cp);
}
```

### ② `sfxdata.tbl` 밖의 경로 5종 — `PlayWAV` 직접 지정 재생
다섯 개 음원은 원판 `sfxdata.tbl`의 1,127개 문자열에서 정확한 경로가 발견되지 않는 설치 아카이브 WAV 경로들이다(`sound\misc\ptesum00.wav`는 번호표의 `Protoss\TEMPLAR\PTeSum00.WAV`와 경로가 다르다).
- [Campaign Index](ref:game-154)가 `0`인 상태에서 트리거의 `PlayWAV("sound\\...")`에 정확한 내부 경로를 넘기면, 번호표에 없는 경로도 게임 설치 파일에서 바로 재생된다.
- 각 음원의 실제 재생 길이에 맞춰 `TalkingPortrait(19, durationMs)` 지속 시간(`1960`, `1190`, `1560`, `2080`, `2840` ms)을 따로 지정해 음성 재생 구간 동안 초상화 `61`의 발화 영상이 유지되게 맞춘다.

## 주의 사항
- **같은 유닛을 선택한 채 DAT만 바꾸면 즉시 다시 그려지지 않을 수 있다.** `0x68AC74` 갱신 검사는 선택된 대표 유닛과 종류가 같으면 재로드를 건너뛰므로, 즉시 전환하려면 다시 선택하거나 `TalkingPortrait`을 함께 호출한다.
- **`PlayWAV` 직접 경로 재생은 캠페인 번호 `0`을 전제로 한다.** [Campaign Index](ref:game-154)가 바뀌어 있으면 경로 해석 규칙이 달라질 수 있다.
- **초상화 번호는 전역 표에 저장된다.** 모드 종료나 초기화 시 `0x662FAE`를 원래 값(`13`)으로 복원한다.
- **멀티플레이에서는 DAT 교체를 동기 구간에서 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 입력은 [Virtual Key Array](ref:eud-596a18)에서 로컬 키를 읽어 빈 [Player Alliances](ref:game-e544) 비트로 동기 중계한다.
