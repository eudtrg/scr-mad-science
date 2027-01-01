# 죽은 일꾼의 광물 줍기

## 영상 설명
사막 무대가 좌우로 나뉘며, 양쪽 모두 파란 넥서스, 빨간 커맨드 센터, 가운데 미네랄 1덩이, 파란 드라군 1기, 빨간 고스트 1기를 배치한다. 하단 HUD는 왼쪽의 소실 횟수(`Lost`)와 양쪽 파란·빨간 광물 적립량을 보여 준다.

- **왼쪽 원판 규칙**: 파란 프로브가 광물을 캐서 돌아가다 빨간 고스트에게 잡히면 들고 있던 광물이 그대로 사라진다. 뒤이어 빨간 SCV가 채광하다 파란 드라군에게 잡혀도 마찬가지로 소실되어 양쪽 모두 광물 0에 머문다.
- **오른쪽 전리품 경제 — 1차 약탈**: 파란 프로브가 광물을 든 채 고스트에게 잡히면 바닥에 광물 조각이 떨어진다. 잠시 뒤 출동한 빨간 SCV가 조각 위를 지나가며 주워 들어 커맨드 센터에 반납하고 빨강 은행에 광물 `+8`이 적립된다.
- **2차 약탈**: 반납을 마친 빨간 SCV가 광물을 새로 캐서 돌아올 때 파란 드라군이 저격하면 새 광물 조각이 떨어진다. 새로 출동한 파란 프로브가 그 조각을 주워 넥서스에 반납하며 파랑 은행에도 `+8`이 적립된다.
- `[L]` **초기화**: 양쪽 일꾼과 광물 수치를 처음 배치로 되돌린다.

## 개념
```
 감시 중인 일꾼 (최대 32기) ── 광물·가스 운반량(+0xCF > 0) 추적
        │
        ▼ 운반 중 사망 (Main Order ID == 0)
 ① 전리품 생성  ── Staredit Availability Flags 비트 0x02 잠시 개방 → 조각(220/222/224/226) 생성 후 즉시 원복
        │
        ▼ 조각 기본 오더 97(Idle Power-Up)이 사방 24px 안의 적격 일꾼 탐색 (소유자 무관)
 ② 자동 습득    ── 조각이 일꾼 손에 붙어 운반자 포인터(+0xD4) 기록
        │
        ▼ stepLoot()가 습득 감지 → convert() 실행
 ③ 자원 환산    ── 일꾼에 광물/가스 표시(+0xE0) + 고정 8(+0xCF) 기록 · 조각 해제 · 반납 오더(90/84) 발행
```

### ① 사망 지점에 캠페인 자원 조각 떨어뜨리기
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

원판에서는 자원을 든 일꾼이 죽으면 들고 있던 광물이나 가스가 그대로 증발한다. 대신 캠페인용 파워업 유닛인 [Mineral Cluster Type 1](reference.md#dat-units-220)과 종족별 가스 조각([Protoss Vespene Gas Orb Type 1](reference.md#dat-units-222), [Zerg Vespene Gas Sac Type 1](reference.md#dat-units-224), [Terran Vespene Gas Tank Type 1](reference.md#dat-units-226))을 활용하면 바닥에 떨어진 진짜 전리품을 만들 수 있다.
- `stepLoot()`은 등록된 감시 일꾼(최대 32기)의 [Worker - Resource Carry Count](reference.md#cunit-cf)를 매 프레임 보며, 자원을 든 채 [Main Order ID](reference.md#cunit-4d)가 `0`으로 바뀐 순간 그 일꾼이 캐던 자원 건물 종류에 맞는 조각 생성을 요청한다(바닥 동시 상한 16개).
- 파워업 조각은 원래 트리거 생성이 막혀 있으므로, `dropLoot()`이 [Units.dat - Staredit Availability Flags](reference.md#eud-661518)의 비트 `0x02`를 생성 직전에만 잠시 켰다가 `CreateUnit` 직후 원래 값으로 바로 되돌린다.

```eps
function convert(u, c) {
    var uid  = wread(c + 0x64);
    var mark = CARRY_GAS;
    var home = ORD_RETURN_GAS;                          // 오더 84: Return Gas
    if (uid == LOOT_MINERALS) { mark = CARRY_MINERALS; home = ORD_RETURN_MINERALS; } // 오더 90

    var seenBy = dwread(u + 0xE4);                      // 인접 Visibility Status 백업
    dwwrite(u + 0xE0, mark);                            // Resource Type (1=가스, 2=광물)
    dwwrite(u + 0xE4, seenBy);                          // 백업 복구
    bwrite(u + 0xCF, LOAD_SIZE);                        // 고정 8 환산
    dwwrite(u + 0xC0, 0);                               // 파워업 연결 해제
    discard(c);                                         // 조각 분리 및 Remove Timer = 1
    dwwrite(u + 0x5C, 0); bwrite(u + 0x4E, 0); bwrite(u + 0x4D, home);
}
```

### ② 24픽셀 자동 습득과 고정 8 자원 환산
바닥에 떨어진 광물 조각(`220`)은 기본 오더 [Idle (Power-Up)](reference.md#dat-orders-97)로 사방 24픽셀 안을 탐색해 조건을 통과한 일꾼(완성·비잠복·비환상·기존 파워업 미보유)에게 소유자([Player ID](reference.md#cunit-4c))를 가리지 않고 달라붙는다.
- 캠페인 조각 자체는 본진에 가져가도 돈이 들어오지 않는다. 그래서 `stepLoot()`이 조각의 운반자 포인터(`+0xD4`)에 일꾼이 잡힌 순간 `convert()`를 돌려 파워업 조각을 진짜 채광 짐으로 바꿔 치운다.
- 일꾼의 [Resource Type](reference.md#cunit-e0)에 광물(`2`) 또는 가스(`1`)를 쓰고 바로 옆 [Visibility Status](reference.md#cunit-e4)를 백업 값으로 복구한 뒤, [Worker - Resource Carry Count](reference.md#cunit-cf)에 고정 `8`을 적는다. 그다음 조각의 연결을 끊고 [Remove Timer](reference.md#cunit-110)를 `1`로 두어 없애며, 일꾼의 [Order Target Unit](reference.md#cunit-5c)을 비우고 [Return Minerals](reference.md#dat-orders-90) 또는 [Return Gas](reference.md#dat-orders-84)를 걸면 주운 일꾼의 가장 가까운 본진으로 광물 8이 [Player Minerals](reference.md#game-00)에 입금된다.
- 습득한 일꾼도 자동으로 감시 목록에 추가되므로, 반납 전에 다시 잡으면 같은 짐을 가로채는 연쇄 약탈도 가능하다(시연의 두 번째 약탈은 빨간 SCV가 첫 짐을 반납한 뒤 새로 캔 짐을 파란 프로브가 주워 오는 장면이다).

## 주의 사항
- **감시 등록 일꾼과 동시 드롭 수 상한이 있다.** `tech.eps`는 `watchWorker()`로 등록한 최대 32기 일꾼과 바닥 최대 16개 조각을 관리한다. 유닛 생성 슬롯이 가득 차거나 지형이 막혀 생성이 실패하면 드롭되지 않는다.
- **습득한 조각은 원래 채광량과 무관하게 고정 8로 환산된다.** 원래 일꾼이 8 미만을 들고 죽었더라도 주울 때 8이 되며, 이미 광물이나 가스를 들고 있던 일꾼이 조각을 주우면 기존 짐을 덮어쓴다.
- **사방 24픽셀 탐색이 반드시 가장 가까운 일꾼을 고르지는 않는다.** 조건을 만족하는 일꾼 여러 기가 24픽셀 안에 겹쳐 있으면 엔진의 탐색 순서에서 먼저 통과한 일꾼이 줍는다.
- **멀티플레이에서는 `stepLoot()`을 모든 플레이어가 같은 프레임에 실행한다.** 조각 생성과 자원 환산은 동기 상태이며, `[L]` 초기화만 싱글용 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
