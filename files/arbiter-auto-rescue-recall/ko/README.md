# 2바이트로 켜는 아비터 자동 구출 리콜

## 영상 설명
왼쪽 후방에 에너지 250을 채운 사람 플레이어(P1) 아비터가 서 있고, 오른쪽 전선에서는 P1 캐리어 1기와 리버 1기가 적 미사일 터렛 3기·포톤 캐논 1기와 맞서 싸운다. 화면 아래 글씨는 단계(`[1/2]`/`[2/2]`), 아비터 에너지, 두 유닛의 실드와 구출 결과다.

- **`[1/2]` 기본 대기 명령**: 아비터의 기본 명령을 바꾸지 않은 상태다. 전선의 캐리어와 리버가 적 포대 화력에 맞아 실드와 체력이 모두 깎이는 동안 후방 아비터는 에너지 250을 쥐고도 리콜을 시전하지 않아 두 기가 모두 파괴된다.
- **`[2/2]` 2바이트 자동 리콜**: 아비터의 기본 명령 두 바이트를 컴퓨터 경계 오더로 바꾸고, 이미 있던 아비터가 새 대기 명령을 읽도록 소유권을 한 번 왕복시킨 뒤 같은 배치로 다시 교전한다. 교전 중 캐리어와 리버의 실드가 거의 바닥나자(시전 순간 표시 실드 `0`과 `1`), 아비터가 클릭 없이 에너지 `150`을 써 리콜(`250 → 100`)을 시전하고 잠시 뒤(28틱 뒤) 두 기가 후방 아비터 옆으로 도착해 모두 살아남는다.

## 개념
```
 ① 아비터 기본 명령 2바이트 (Units.dat, 유닛 71)
      Computer Init Action (0x662EE7) ── 130 → 160 (Guard (Computer))
      Idle Order           (0x6648DF) ──   2 → 160 (Guard (Computer))
      Human Init Action               ── 130 그대로 유지 (은폐장 보존)
        │
        ▼ 9프레임마다 (Order Queue Timer == 0)
 ② 컴퓨터 경계 오더 (160) ── 플레이어 종류를 묻지 않고 내장 AI 주문 판단 실행
        │                    쓸 주문이 없으면 156(Script (Computer)) → 다시 160
        ▼
 ③ 리콜 발동 조건 모두 충족
      기술(Recall) 개방·연구 · 에너지 ≥ 150 · 스테이시스 비활성
      · 교전 중인 아군 후보의 실드 저하
        │
        ▼
 ④ Use Ability (Recall) (137) 자동 시전 ── 정상 대기 타이머 뒤 후방 아비터 옆으로 도착
```

### ① 아비터 2바이트 — 사람 아비터를 컴퓨터 경계 순환에 넣는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

바꾸는 유닛 데이터는 [Protoss Arbiter](reference.md#dat-units-71)(`71`)의 기본 명령 두 칸뿐이다. 구출받는 캐리어와 리버의 데이터는 한 바이트도 건드리지 않는다.
- [Units.dat - Computer Init Action](reference.md#eud-662ea0)(`0x662EA0 + 71 = 0x662EE7`)과 [Units.dat - Idle Order](reference.md#eud-664898)(`0x664898 + 71 = 0x6648DF`) 두 바이트에 [Guard (Computer)](reference.md#dat-orders-160)(`160`)을 쓴다.
- [Units.dat - Human Init Action](reference.md#eud-662268)은 원판 `130`([Script (Cloak Nearby Units)](reference.md#dat-orders-130)) 그대로 둔다. 새로 태어나는 아비터가 먼저 `130`으로 보조 은폐장([Secondary Order ID](reference.md#cunit-a6) `131`)을 펼친 뒤 Idle Order를 따라 `160`으로 넘어가 은폐장과 자동 시전을 함께 유지한다.
- [Guard (Computer)](reference.md#dat-orders-160)는 유닛이 사람 소유인지([AI Data](reference.md#cunit-134)가 `0`인지) 따지지 않고 9프레임 주기([Order Queue Timer](reference.md#cunit-85))마다 내장 AI 주문 판단을 부른다. 쓸 주문이 없으면 [Script (Computer)](reference.md#dat-orders-156)으로 갔다가 Computer Init Action인 `160`으로 바로 돌아오므로 대기 순환이 끊기지 않는다.

```eps
// 아비터(71)의 컴퓨터 초기 명령·대기 복귀 명령 2바이트만 160(Guard (Computer))으로 변경
var initial;
var idle;
function enable() {
    initial = bread(0x662EE7);          // Units.dat - Computer Init Action [71]
    idle    = bread(0x6648DF);          // Units.dat - Idle Order [71]
    bwrite(0x662EE7, 160);
    bwrite(0x6648DF, 160);
}
function restore() {
    bwrite(0x662EE7, initial);
    bwrite(0x6648DF, idle);
    return (bread(0x662EE7) == initial && bread(0x6648DF) == idle) ? 1 : 0;
}
```

### ② 자동 리콜 발동 조건 — 실드·교전·기술·에너지가 함께 맞물린다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

내장 AI 주문 판단이 [Use Ability (Recall)](reference.md#dat-orders-137)을 고르려면 네 조건이 함께 맞아야 한다.
- **기술과 경쟁 주문 정리**: 리콜(`21`)이 [SC Technologies Available (0-23)](reference.md#game-dd34)과 [SC Technologies Researched (0-23)](reference.md#game-de54)에 모두 `1`로 열려 있어야 한다. 아비터가 적에게 [Use Ability (Stasis Field)](reference.md#dat-orders-147)를 먼저 쓰지 않도록 시연에서는 스테이시스(`22`)를 꺼 두었다.
- **에너지와 판단 주기**: [Energy](reference.md#cunit-a2)가 리콜 비용 `150` 이상이어야 하며(시연에서는 에너지 업그레이드 `44`로 최대 `250`을 확보), 9프레임 판단 주기가 돌아올 때마다 후보를 검사한다.
- **리콜 후보는 네 종류로 한정된다.** 아비터가 있는 지역이 안전하다고 판정되면 같은 플레이어의 캐리어, 리버, 간트리서, 워브링어만 리콜 후보로 검사한다. [Order Target Unit](reference.md#cunit-5c)이 있고 화면에 표시되는 [Shield Points](reference.md#cunit-60)가 `10` 이하여야 한다. 리콜은 즉시 순간이동이 아니라 정상 시전 대기 타이머(22카운트)를 거쳐 잠시 뒤(시연에서는 28틱 뒤) 아비터 주변으로 이동한다.

### ③ 이미 맵에 있는 아비터의 재진입
기본 명령 두 바이트를 바꾼 뒤에 새로 생산된 아비터는 자동으로 `160` 순환에 들어가지만, 맵에 이미 서 있던 아비터는 기존 대기 오더에 머물러 있다.
- 시연에서는 2막 시작 틱에 `GiveUnits`로 아비터 소유권을 `P1 → P8 → P1`로 같은 틱에 왕복시켜, 엔진이 새 대기 오더(`160`)를 다시 부여하게 한다. [Main Order ID](reference.md#cunit-4d)에 `160`을 직접 써서 진입시킬 수도 있다.

```eps
// 같은 틱에 소유권을 왕복해 이미 배치된 아비터가 새 대기 명령(160)을 읽게 한다
T.enable();
GiveUnits(All, 71, P1, 64, P8);
GiveUnits(All, 71, P8, 64, P1);
```

## 주의 사항
- **아비터 기본 명령 두 바이트는 모든 플레이어가 같이 쓴다.** 바꾼 동안에는 다른 플레이어의 아비터도 `160` 대기 순환에 들어간다. 기능을 끌 때는 저장해 둔 원래 두 바이트로 되돌리고, 이미 `160`에 있는 아비터는 일반 대기 명령으로 돌려놓는다.
- **리콜 전용으로 쓰려면 스테이시스를 꺼 둔다.** 아비터에게 [Use Ability (Stasis Field)](reference.md#dat-orders-147)가 열려 있으면 교전 중인 적 무리를 보고 리콜 대신 스테이시스를 먼저 고를 수 있다.
- **대기 중인 아비터는 평타를 알아서 쏘지 않는다.** `160` 상태에서 AI 정보가 없는 사람 아비터는 자동 기본 공격을 건너뛰므로, 리콜 외에 평타 사격이 필요하면 직접 공격·홀드 명령을 내린다.
- **시연의 두 막은 대조 조건을 맞춘 전투다.** 1막과 2막 모두 캐리어·리버의 시작 체력 비율(65%·75%), 인터셉터 보충 시점, 적 포대 체력 회복을 동일하게 맞춰 구출 동작만 대조한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 유닛 데이터 표와 소유권 전환은 동기 상태이므로 로컬 플레이어 분기 안에서 호출하지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
