# 격리실 철문 하나로 깨어나는 적 지상군

> 도달 불가 표식이 찍힌 영웅 앞에서는 적 컴퓨터 지상군이 바로 옆에서도 무시하고 지나친다. 그런데 틈으로 갈라진 옆 격리실의 닫힌 철문 하나를 표준 트리거로 열면 전역 표식 초기화가 걸려 광장의 적 지상군이 깨어나 덮친다.

![시연 영상](result/video.mp4)

## 영상 설명
같은 화면 안에서 2타일 틈을 사이에 두고 왼쪽 격리실(닫힌 철문, 테란 비콘, 무적 P1 마린)과 오른쪽 광장(P2 컴퓨터 지상군 30기 — 질럿 12·저글링 14·울트라리스크 4, 공중 대조군 뮤탈리스크 1기, P1 영웅 [Fenix (Zealot)](ref:dat-units-77))이 놓여 있다. 철문과 광장 영웅 사이의 가로 거리는 352픽셀이다.

- **1막(철문 닫힘 — 지상군 무시, 공중만 공격)**: 영웅이 적 지상군 30기 한가운데를 걸어 다녀도 지상군은 공격 판정 `0`·이동 `0`으로 완전히 무시한다. 반면 공중 유닛인 뮤탈리스크 1기만은 영웅을 계속 공격한다.
- **2막(격리실 철문 개방 → 전역 기상)**: 왼쪽 격리실의 마린을 비콘 위로 옮기면 표준 `SetDoodadState(Disable)` 트리거가 철문을 연다. 문이 열린 뒤 50틱 후 영웅의 도달 불가 표식이 풀리고, 광장의 지상군 30기 중 최대 29기가 공격 판정에 들어가며 최대 27기가 24픽셀 이상 이동해 영웅에게 몰려든다.
- `[L]` **초기화**: 철문을 다시 닫고 격리실과 광장을 처음 상태로 되돌린다.
- 하단 HUD의 `Ground Ignore Hero`와 `Ground Enemies Rush Hero!`는 공격 계열 오더 또는 영웅 표적을 보유한 지상군 수 기준으로 집계한다.

## 개념
```
 ① 표식 각인 ── 화면 밖 밀폐 방의 P3 울트라리스크 1기가 틈 너머 영웅 도달 실패
                → 영웅의 Status Flags 비트 0x80(도달 불가) 설정 후 울트라 제거
     │
     ▼
 ② 문 닫힘 구간 ── P2 컴퓨터 지상군: 무기 사거리 밖 0x80 표적 무시 (공격 0 · 이동 0)
                   P2 공중 뮤탈리스크: 0x80 필터를 거치지 않고 정상 공격
     │
     ▼ (왼쪽 격리실 마린이 비콘 도달 → SetDoodadState(Disable)로 문 205 개방)
 ③ 전역 초기화 요청 ── 원판 문 열기 신호가 전역 도달 불가 표식 초기화 플래그를 켬
     │
     ▼ (다음 주기 경로 초기화 검사, 문 개방 50틱 후)
 ④ 광장 일괄 기상 ── 활성 목록 전체의 0x80 비트 해제 → 광장 적 지상군이 영웅에게 쇄도
```

### ① 도달 불가 표식(`0x80`) — 컴퓨터 지상군만 건너뛰는 표적 필터
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

화면 오른쪽 밖 밀폐된 3×3 방에 놓인 P3 울트라리스크 1기가 틈 너머의 P1 [Fenix (Zealot)](ref:dat-units-77)에게 접근하다 경로가 막히면, 엔진이 영웅의 [Status Flags](ref:cunit-dc)에 도달 불가 표식 비트(`0x80`)를 찍는다. 표식이 찍히자마자 시연은 P3 울트라리스크를 제거하고 P2를 적대로 돌린다.
- `0x80` 비트가 켜진 대상은 무기 사거리 밖에 있을 때 컴퓨터 지상 공격자의 표적 탐색 필터에서 걸러진다. 그래서 영웅이 광장의 근접 지상군 30기(질럿 12·저글링 14·울트라 4) 사이를 걸어 다녀도 지상군은 움직이지 않는다.
- 공중 유닛은 지상 경로 막힘과 무관하므로 P2 뮤탈리스크 1기는 표식이 켜진 상태에서도 영웅을 곧장 공격한다.

```eps
// tech.eps는 순수 읽기 전용으로 영웅의 0x80 표식과 철문의 개방 상태(0x400)만 감시한다
const FLAG_UNREACHABLE = 0x80;
const FLAG_DOODAD_OPEN = 0x400;

function hasUnreachableFlag(u) {
    if (!isAliveUnit(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_UNREACHABLE) != 0) return 1;
    return 0;
}
function isDoorOpened(u) {
    if (!isUnitSlotPresent(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_DOODAD_OPEN) != 0) return 1;
    return 0;
}
```

### ② 실내 문 열기가 전역 표식 초기화를 부르는 이유
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

실내 지형에서 문([Left Upper Level Door](ref:dat-units-205))이 열리면 막혀 있던 경로가 새로 트일 수 있다. 그래서 표준 `SetDoodadState(Disable)`로 철문을 열면, 원판 문 열기 신호가 끝나는 지점에서 엔진이 전역 도달 불가 표식 초기화 요청을 `1`로 세운다.
- 이 요청은 문 주변만 훑지 않고 다음 주기 경로 초기화 검사 때 활성 유닛 목록 전체의 [Status Flags](ref:cunit-dc)에서 `0x80` 비트를 일괄 지운다.
- 덕분에 철문과 2타일 틈으로 완전히 갈라진 오른쪽 광장의 영웅도 표식이 풀리고, 다음 순간 지상군들이 [Attack Unit (Normal)](ref:dat-orders-10)·[Attack Ground (Unused)](ref:dat-orders-12)·[Attack Move](ref:dat-orders-14)로 영웅([Order Target Unit](ref:cunit-5c) 또는 [Auto-Target Unit](ref:cunit-7c))을 잡으며 덮친다.

```eps
// 왼쪽 격리실 비콘에 마린이 올라서면 표준 SetDoodadState(Disable)로 중립 문(205)을 연다
boxLoc(LOC_BEACON, BEACON_X, BEACON_Y, 44);
if (Bring(P1, AtLeast, 1, T.UID_MARINE, LOC_BEACON)) {
    if (doorTriggerSent == 0 && phase >= 1) {
        boxLoc(LOC_DOOR, DOOR_X, DOOR_Y, 64);
        SetDoodadState(Disable, T.UID_DOOR, P12, LOC_DOOR);
        doorTriggerSent = 1;
    }
}
```

## 주의 사항
- **도달 불가 표식(`0x80`)은 무기 사거리 밖의 컴퓨터 지상 공격자에게만 작용한다.** 공중 유닛이나 인간 플레이어 유닛, 이미 근접 사거리에 맞닿은 적은 무시하지 않는다.
- **문을 연 프레임에 즉시 풀리지 않고 다음 주기 경로 검사에서 해제된다.** 시연에서도 문 개방 후 약 50틱 뒤에 영웅의 `0x80` 비트가 꺼지며 지상군 반응이 시작된다.
- **광장의 모든 유닛이 동시에 한꺼번에 이동하지는 않는다.** 30기 중 주변 충돌과 사거리에 따라 최대 29기가 공격 판정에 들어가고 27기가 24픽셀 이상 이동한다.
- **표식 각인과 문 열기·전역 해제 본체는 모두 순정 엔진과 표준 트리거로 동작한다.** 시연 맵에서는 [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), `[L]` 리셋 키([Virtual Key Array](ref:eud-596a18)), HUD 계측에만 EUD를 사용한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
