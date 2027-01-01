# 열두 명이 쏴도 한 발씩만 맞는 보스

## 영상 설명
왼쪽과 오른쪽 경기장에 체력 400(방어력 0·재생 없음)의 보스 울트라리스크 한 기와 드라군 12기가 똑같은 거리로 배치된다. 왼쪽은 페닉스 드라군에 84번 행의 24개 열을 그대로 복제한 67번 대조 무기를 달았고, 오른쪽은 드라군에 무기 84를 달아 무기 번호 하나만 다르다. 하단 HUD는 보스 체력과 `[K]` 시 나타나는 저글링 처치 수를 보여 준다.

- **보스 일제사격 대조**: 양쪽 12기가 32틱 박자마다 같은 틱에 40 피해 탄환을 일제 사격한다. 왼쪽 보스는 첫 일제사격에 체력 400이 한 번에 깎여 즉사하지만, 오른쪽 보스는 12발이 동시에 꽂혀도 한 박자에 40씩만 줄어들며 버틴다.
- `[K]` **흩어진 저글링 12기**: 양쪽 경기장에 저글링 12기씩이 땅에서 올라와 각 드라군의 표적이 된다. 중복 억제 표식은 맞는 유닛마다 따로 붙으므로, 오른쪽에서도 12기가 한 번의 일제사격에 모두 쓰러진다. `[L]`은 경기장을 처음부터 다시 시작한다.

## 개념
```
 무기 84(Psi Storm) 행을 드라군 유도탄(Behavior 1 · Graphics 159 · Effect 3 · 반경 1/1/1)으로 교체
     │
     ▼ 드라군 12기 일제사격 명중 → 스플래시 피해 처리(Effect 2·3·5 공통 경로) 진입
 ① 무기 번호 84 검사 ── 표적 유닛의 Storm Timer 확인
     ├─ 0 (이번 구간 첫 타격) : 표식 설정 + 피해 40 적용
     └─ > 0 (이미 맞은 상태)  : 피해 0으로 건너뜀
     │
     ▼ 표적 개체의 Cycle Counter가 8에 닿을 때마다 표식 자동 감소·해제
 ② 흩어진 표적       ── 각 저글링이 자기 Storm Timer를 따로 가져 12기 모두 한 번에 피격
```

### ① 무기 번호 84에 묶인 중복 억제 — 스톰 구름을 유도탄으로 갈아 끼운다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

범위 피해 처리(효과 `2`·`3`·`5` 공통 경로와 효과 `24`의 2차 분기)는 피해를 주기 전에 무기 번호가 `84`([Psi Storm](reference.md#dat-weapons-84))인지 확인한다. 무기 번호가 `84`이면 맞을 유닛의 [Storm Timer](reference.md#cunit-11b)를 읽어 이미 켜져 있으면 피해를 건너뛰고, 비어 있으면 표식을 세운 뒤 피해를 적용한다.
- 이 검사는 스톰 구름 개체가 아니라 무기 번호 `84` 자체에 매여 있다. 그래서 `enableFocusCap()`으로 13개 핵심 칸을 덮어 [Protoss Dragoon](reference.md#dat-units-66)의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)을 `84`로 바꾸고, 84번 행의 [Weapons.dat - Graphics](reference.md#eud-656ca8)(`159`), [Weapons.dat - Behavior](reference.md#eud-656670)(`1`, 표적 추적), [Weapons.dat - Effect](reference.md#eud-6566f8)(`3`, 같은 소유자 제외 범위 피해), [Weapons.dat - Splash Inner Radius](reference.md#eud-656888)·[Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8)·[Weapons.dat - Splash Outer Radius](reference.md#eud-657780)(`1 / 1 / 1`), [Weapons.dat - Damage Amount](reference.md#eud-656eb0)(`40`)를 설정한다.
- 왼쪽 대조군([Fenix (Dragoon)](reference.md#dat-units-78))은 [Phase Disruptor (Fenix-Dragoon)](reference.md#dat-weapons-67)의 24개 열을 84번과 한 바이트도 다르지 않게 복제해, 순수하게 무기 번호 `67` 대 `84`의 차이만 비교한다.

```eps
// tech.eps: 핵심 13칸 설정 (드라군 무기 84 지정 + 84번 행을 유도탄으로 재구성)
const CELL_VALUE = [
    84, 84,   // Dragoon Ground / Air Weapon = 84
    159,      // Graphics = 159 (드라군 탄환)
    3, 192,   // Target Flags = 공중+지상, Max Range = 192
    3, 1, 3,  // Damage Type = Normal, Behavior = 1(유도), Effect = 3(아군 제외 스플래시)
    1, 1, 1,  // Splash Inner / Middle / Outer = 1 / 1 / 1
    40, 30    // Damage = 40, Cooldown = 30
];
```

### ② 개체별 8틱 표식 주기와 박자 동기화
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

표적의 [Storm Timer](reference.md#cunit-11b)는 맞은 뒤 고정 8프레임이 아니라, 각 유닛의 자체 [Cycle Counter](reference.md#cunit-122)가 `8`이 되는 틱마다 1씩 줄어들며 지워진다.
- 따라서 같은 표식 갱신 구간 안에 도착한 탄환은 몇 발이든 한 번만 피해를 주지만, 탄환 도착 시각이 표적의 갱신 경계 양쪽으로 걸치면 같은 일제사격 안에서도 두 발 이상이 들어갈 수 있다.
- 시연 무대는 보스([Zerg Ultralisk](reference.md#dat-units-39))의 [Cycle Counter](reference.md#cunit-122)가 `1`인 틱을 기준점으로 잡고, 8의 배수인 `32`틱(`BEAT = 32`)마다 모든 드라군의 [Order Queue Timer](reference.md#cunit-85)와 [Ground Weapon Cooldown](reference.md#cunit-55)을 `0`으로 맞춰 일제사격이 매번 갱신 경계 안쪽에 모이게 제어한다.

```eps
// stage.eps: 보스의 Cycle Counter == 1에 맞춰 32틱(4x8) 간격으로 일제사격 정렬
if (base == 0 && sTick >= FIRST && bread(boss[1] + 0x122) == 1) base = sTick;
if (base != 0 && (sTick - base) % 32 == 0) {
    for (var n = 0; n < 24; n++) {
        bwrite(goon[n] + 0x85, 0);   // Order Queue Timer = 0
        bwrite(goon[n] + 0x55, 0);   // Ground Weapon Cooldown = 0
    }
}
```

## 주의 사항
- **사격이 흩어지면 한 묶음에서도 여러 발이 들어갈 수 있다.** 중복 억제는 피격 후 고정 8프레임 무적이 아니라 표적별 8틱 갱신 경계에 따르므로, 경계를 가로질러 탄이 도착하면 추가 피해가 들어간다.
- **반경 `1 / 1 / 1`은 극소 범위 피해다.** 범위 검사는 후보의 충돌 상자와 착탄 지점 거리를 비교하므로, 표적과 충돌 상자가 맞닿거나 겹친 다른 적 유닛이 함께 맞을 수 있다.
- **효과 `3`만 이 규칙에 닿는 것은 아니다.** 효과 `2`(원판 스톰)·`3`·`5`의 공통 범위 분기와 효과 `24`의 2차 분기 모두 같은 검사를 거치며, 여기서는 같은 소유자 아군을 피하려고 효과 `3`을 골랐다.
- **하이 템플러와 같은 맵에서 쓰지 않는다.** 무기 `84` 전역 행을 덮어쓰므로 하이 템플러의 사이오닉 스톰도 바뀐 유도탄으로 동작한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 13칸 설정은 맵 시작 시 1회지만 시연의 박자 정렬과 `[K]`·`[L]` 입력([Virtual Key Array](reference.md#eud-596a18))이 별도로 돌며, 멀티플레이에서는 키 입력을 동기 명령으로 바꿔야 한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
