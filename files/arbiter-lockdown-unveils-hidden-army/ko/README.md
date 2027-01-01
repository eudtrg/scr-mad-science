# 아비터를 묶으면 군대가 나타난다

## 영상 설명
눈밭 오른쪽에는 탐지기가 없는 파란 방어선(시즈 탱크 6기, 골리앗 6기, 마린 10기와 나중에 합류하는 예비 탱크 12기)이 자리 잡고, 중앙 왼쪽에서 빨간 프로토스 군대 48기(질럿·드라군·아콘)가 전진한다. 화면 맨 왼쪽 멀리에는 빨간 아비터와 빨간 메딕, 파란 고스트가 떨어져 서 있다. 하단 HUD는 아비터 은폐장 상태와 시야에 보이는 빨간 병력 수(`seen of alive`), 조작 키(`[J]`·`[K]`·`[L]`)를 보여 준다.

- **일반 은폐장 → 맵 전체 은폐**: 처음에는 원판 은폐장 범위라 48기가 그대로 보이며 행군한다. 광역 은폐장을 켜는 순간 눈밭 위의 적 군대가 한꺼번에 사라져 방어선이 사격을 멈춘다.
- `[J]` **락다운**: 파란 고스트가 왼쪽의 아비터에 락다운을 건다. 은폐 공급이 끊기자 약 1.5~1.6초에 걸쳐 방어선 바로 앞의 적 48기가 일제히 드러나 교전이 벌어진다.
- `[K]` **리스토레이션**: 빨간 메딕이 아비터의 락다운을 풀면 살아남은 병력과 북쪽에서 합류하는 증원군 24기가 다시 은폐 상태로 숨어든다. 다시 `[J]`로 락다운을 걸면 불어난 군대가 한 번 더 모습을 드러낸다.
- `[L]` **초기화**: 장면을 처음 배치로 되돌린다.

## 개념
```
 아비터 공중 무기 ── 125번 무기 연결 (표적 0 · 최대 사거리 4,096픽셀)
        │
        ▼ 매 프레임 은폐장 갱신 (보조 오더 131)
 ① 맵 전체 은폐 ── 64×64 맵 안 같은 플레이어 소속 은폐 가능 병력 전부 은폐
        │
        ▼ 고스트 락다운 명중 (Lockdown Timer > 0)
 ② 은폐장 중단  ── 아비터 정지로 은폐 공급 중단 · 약 1.5~1.6초에 걸쳐 적 48기 노출
        │
        ▼ 메딕 리스토레이션 (Lockdown Timer = 0)
 ③ 재은폐       ── 다음 갱신부터 생존 병력과 증원군까지 다시 은폐
```

### ① 공중 무기 사거리로 넓히는 은폐장 반경
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

[Protoss Arbiter](reference.md#dat-units-71)의 은폐장 반경은 별도의 고정 상수가 아니라 자기 공중 무기의 최대 사거리 계산을 따른다. 원판 공중 무기인 [Phase Disruptor Cannon (Normal)](reference.md#dat-weapons-77)의 사거리를 그대로 늘리면 지상 무기 사거리까지 같이 바뀌거나 원거리 사격이 발생한다. 그래서 다른 어떤 유닛도 쓰지 않는 125번 무기([Unknown125](reference.md#dat-weapons-125))를 빌려 아비터 전용 은폐장 자로 삼는다.
- 125번 무기는 원판에 표적 플래그·피해·사거리 값이 들어 있으므로, 먼저 [Weapons.dat - Target Flags](reference.md#eud-657998)를 `0`으로 꺼서 아비터가 맵 건너편을 쏘지 못하게 막는다.
- [Weapons.dat - Maximum Range](reference.md#eud-657470)를 `4096`(64×64 맵 전체를 덮는 픽셀 반경)으로 쓰고, [Units.dat - Air Weapon](reference.md#eud-6616e0)의 아비터 칸을 `125`로 바꾼다.
- 핵심 데이터 변경은 표적 2바이트, 사거리 4바이트, 공중 무기 1바이트를 합쳐 모두 7바이트이며 게임 시작 시 한 번만 써 두면 된다. 128×128 맵이라면 사거리를 `6144`로 늘린다.

```eps
const ARBITER = 71;
const SPARE   = 125;                        // 다른 유닛이 쓰지 않는 무기 슬롯
const AIR_WEAPON = 0x6616E0 + ARBITER;      // Units.dat - Air Weapon (1B)
const TARGETS    = 0x657998 + SPARE * 2;    // Weapons.dat - Target Flags (2B)
const RANGE      = 0x657470 + SPARE * 4;    // Weapons.dat - Maximum Range (4B)
const PHASE_DISRUPTOR = 77;
const WHOLE_MAP = 4096;

function enable() {
    wwrite(TARGETS, 0);                     // 공중 공격 비활성화
    dwwrite(RANGE, WHOLE_MAP);              // 은폐장 반경 4,096px
    bwrite(AIR_WEAPON, SPARE);              // 아비터 공중 무기 교체
}
```

### ② 락다운과 리스토레이션으로 여닫는 은폐 공급
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

아비터는 보조 오더 [Cloak Nearby Units (Freezes the casting unit)](reference.md#dat-orders-131)로 범위 안의 유닛에 은폐 상태를 계속 공급한다.
- 고스트가 [Use Ability  (Lockdown)](reference.md#dat-orders-115)을 맞혀 아비터의 [Lockdown Timer](reference.md#cunit-117)가 올라가면 아비터의 행동과 보조 오더 갱신이 멈춘다.
- 은폐장 공급이 끊기면 숨어 있던 병력의 [Status Flags](reference.md#cunit-dc) 은폐 비트(`0x300`)가 풀리며 약 1.5~1.6초에 걸쳐 방어선 앞 48기가 모두 시야에 드러난다.
- 메딕이 [Use Ability (Restoration)](reference.md#dat-orders-180)으로 락다운을 지우면 아비터의 은폐장 갱신이 재개되어 살아남은 병력과 새로 합류한 증원군까지 다시 숨는다.
- 무대에서는 아비터 생성 4프레임 뒤에 [Hold Position (Normal)](reference.md#dat-orders-107)을 내려 은폐장이 켜진 채 제자리를 지키게 두고, 각 적 유닛의 [Status Flags](reference.md#cunit-dc)와 [Visibility Status](reference.md#cunit-e4)로 방어선 시야 노출 수를 센다.

## 주의 사항
- **같은 소유자의 은폐 가능 유닛만 숨긴다.** 은폐장은 아비터와 [Player ID](reference.md#cunit-4c)가 같은 유닛에만 걸린다. 동맹 플레이어 유닛, 건물, 환영, 다른 아비터는 숨지 않으며 상대방에게 탐지기가 있으면 은폐 중에도 그대로 보인다.
- **전역 데이터 표를 바꾸므로 맵의 모든 아비터에 같이 적용된다.** 같은 편 아비터가 둘 이상 살아 있으면 전부를 묶거나 잡아야 은폐장이 꺼진다. 원래대로 돌릴 때는 `AIR_WEAPON`을 `77`로 되돌린다.
- **공중 공격이 없는 아비터가 된다.** 125번 무기의 표적을 `0`으로 끄기 때문에 아비터는 공중 유닛을 쏘지 못한다. 지상 무기는 그대로 남으므로 지상 사격은 유지된다.
- **시연의 키 입력은 로컬 키를 읽는다.** `[J]`·`[K]`·`[L]` 입력은 혼자 체험할 때 쓰는 [Virtual Key Array](reference.md#eud-596a18) 분기다. 멀티플레이에서는 7바이트 설정과 주문 발동 조건을 모든 플레이어가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
