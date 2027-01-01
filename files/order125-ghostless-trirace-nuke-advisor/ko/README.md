# SCV 하나로 울리는 세 종족 핵 감지 경보

## 영상 설명
고스트·핵 사일로·핵미사일이 단 하나도 없는 실내 복도 무대에 세 종족 비컨(왼쪽 빨간 저그, 가운데 파란 테란, 오른쪽 노란 프로토스)과 호위 병력이 아치형으로 배치되어 있다. 플레이어는 청록색 P1 SCV 한 기만 조종한다. 하단 HUD는 `Ghost: 0 Silo: 0`, 현재 종족 경보 모드, 누적 경보 횟수를 표시한다.

- **저그 비컨(왼쪽)**: SCV를 왼쪽 저그 비컨 위로 이동시키면 종족 선택 칸을 `0`(저그)으로 바꾸고 SCV에 핵 발사 경보 단계를 실행한다. 저그 경로의 핵 경고음과 화면 하단 중앙의 공식 흰색 경고문(`Nuclear launch detected.`), 스캔 펄스, 미니맵 핑이 동시에 뜬다.
- **테란 비컨(가운데)**: SCV가 가운데 테란 비컨을 밟으면 종족 선택 칸을 `1`(테란)으로 바꿔 테란 경로의 핵 경고음과 공식 경고문을 울린다.
- **프로토스 비컨(오른쪽)**: SCV가 오른쪽 프로토스 비컨을 밟으면 종족 선택 칸을 `2`(프로토스)로 바꿔 프로토스 경로의 핵 경고음과 공식 경고문을 울린다. 세 번 모두 핵미사일 낙하나 피해 없이 SCV가 그대로 살아남는다.
- `[L]` **초기화**: 종족 선택 칸을 테란(`1`)으로 되돌리고 경고문과 스캔을 비운 뒤 SCV를 시작 위치로 되돌린다.

## 개념
```
 ① SCV가 종족 비컨 진입 ── Console Index (0x57F1E2)에 0(저그) / 1(테란) / 2(프로토스) 기록
        │
 ② SCV에 핵 발사 오더(Attack (Nuke), Order 125) 경보 단계 주입
    Connected Unit = SCV 자기 자신 (NULL 중단 우회)
    Main Order Timer = 10 (<= 45 조건 통과) · Order Queue Timer = 0 (즉시 실행)
    Main Order State = 1 · Main Order ID = 125
        │
        ▼ 다음 오더 처리 틱 (상태 1 실행)
 ③ 공식 핵 경고음(종족별 경로) + 공식 경고 문자열 1047(Display Text 슬롯 12) 출력
    엔진이 Main Order State를 1 ─▶ 2로 전진
        │
        ▼ 다음 프레임 상태 >= 2 감지
 ④ SCV를 즉시 Guard (Player)(Order 3)로 복귀 · Connected Unit = 0 정리 (미사일 단계 미진입)
```

### ① 고스트 없이 경보 단계만 뽑아내기 — 오더 125 상태 1과 즉각 복귀
→ 개념 카드: [현재 오더](concepts/current-order.md)

핵 발사 오더인 [Attack (Nuke)](reference.md#dat-orders-125)는 고스트 전용으로 잠겨 있지 않아 [Terran SCV](reference.md#dat-units-7)에도 직접 걸 수 있다.
- 상태가 `5` 미만일 때 [Connected Unit](reference.md#cunit-80)이 `0`이면 오더가 곧바로 중단되므로, SCV의 [Connected Unit](reference.md#cunit-80)에 자기 자신 포인터(`u`)를 잠시 넣어 중단 검사를 통과시킨다.
- [Main Order Timer](reference.md#cunit-54)를 `10`(`<= 45`), [Order Queue Timer](reference.md#cunit-85)를 `0`, [Main Order State](reference.md#cunit-4e)를 `1`, [Main Order ID](reference.md#cunit-4d)를 `125`로 써 주면, 엔진이 오더를 실행하는 차례에 상태 `1`을 통과하며 원판 경고 문자열 `1047`(`Nuclear launch detected.`)을 [Display Text](reference.md#eud-640b60) 12번 슬롯(`0x641598`)에 찍고 종족별 핵 경고음을 재생한 뒤 상태를 `2`로 넘긴다.
- 다음 프레임에 `consumeAlertAndRestore()`가 상태 `2` 이상으로 넘어간 것을 감지하면 즉시 [Main Order ID](reference.md#cunit-4d)를 [Guard (Player)](reference.md#dat-orders-3)로, [Main Order State](reference.md#cunit-4e)·[Main Order Timer](reference.md#cunit-54)·[Connected Unit](reference.md#cunit-80)을 모두 `0`으로 정리해 후속 미사일 연결 단계로 넘어가지 않게 차단한다.

```eps
const ADDR_ADVISOR_RACE = 0x57F1E2; // Console Index (0=저그, 1=테란, 2=프로토스)
const ORD_GUARD         = 3;
const ORD_NUKE_LAUNCH   = 125;

function fireGhostlessNukeAlert(u, race) {
    if (!isAliveUnit(u) || race > 2) return 0; // 0/1/2 범위 외 값 차단
    bwrite(ADDR_ADVISOR_RACE, race);
    dwwrite(u + 0x80, u);                      // Connected Unit != 0 (중단 우회)
    bwrite(u + 0x54, 10);                      // Main Order Timer <= 45
    bwrite(u + 0x85, 0);                       // Order Queue Timer = 0
    bwrite(u + 0x4E, 1);                       // 상태 1: 경보 발송 단계
    bwrite(u + 0x4D, ORD_NUKE_LAUNCH);
    return 1;
}

function consumeAlertAndRestore(u) {
    if (bread(u + 0x4D) == ORD_NUKE_LAUNCH && bread(u + 0x4E) >= 2) {
        bwrite(u + 0x4D, ORD_GUARD);           // 상태 2 감지 즉시 복귀
        bwrite(u + 0x4E, 0);
        bwrite(u + 0x54, 0);
        dwwrite(u + 0x80, 0);
        return 1;
    }
    return 0;
}
```

### ② 1바이트 종족 선택 칸 — 저그·테란·프로토스 세 종족 경고음 전환
상태 `1`이 경고음을 고를 때 [Console Index](reference.md#game-f2)(`0x57F1E2`, 1바이트)를 인자로 넘긴다. 이 바이트를 `0`(저그), `1`(테란), `2`(프로토스)로 바꿔 두고 오더 `125` 상태 `1`을 발동하면, 고스트나 사일로 없이도 원판 기본 음성 자료의 세 종족 핵 경고 경로가 그대로 번갈아 울린다.

## 주의 사항
- **상태 2가 다시 실행되기 전에 반드시 복귀시킨다.** 타이머 값이 양수(`10`)여도 상태 `2`는 위치 판정에 따라 다음 미사일 연결 단계로 진입할 수 있으므로, 타이머에만 의존하지 말고 상태 `2` 감지 즉시 `consumeAlertAndRestore()`로 오더와 [Connected Unit](reference.md#cunit-80)을 정리한다.
- **`0x57F1E2`에는 반드시 `0`, `1`, `2`만 쓴다.** `3` 이상의 값을 쓰면 아나운서 팩이 적용된 클라이언트에서 경계 밖 참조 크래시가 날 수 있으므로 쓰기 직전 `race > 2` 가드를 둔다.
- **Display Text 12번 슬롯(`0x641598`)을 덮어쓰지 않는다.** 공식 중앙 핵 경고문은 12번 슬롯을 쓰므로 같은 슬롯에 쓰는 출력 함수(`eprintf` 등)를 피하고 일반 채팅 줄(9~10번 줄)에 HUD를 띄운다.
- **멀티플레이에서는 오더 주입을 동기 구간에서 실행한다.** [Attack (Nuke)](reference.md#dat-orders-125) 주입은 동기 상태이며, [Console Index](reference.md#game-f2)는 로컬 UI 음성 선택 값이다. 시연의 `[L]` 초기화 키는 [Virtual Key Array](reference.md#eud-596a18)에서 읽어 빈 [Player Alliances](reference.md#game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
