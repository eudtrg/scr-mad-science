# 스테이시스가 풀려도 무적이 남는 얼음 세례

## 영상 설명
왼쪽에는 원판 마린 6기(전열 4기·후열 2기), 오른쪽에는 체력 40·방어력 0을 마린과 똑같이 맞춘 레이너 마린 6기(전열 4기·후열 2기)가 대칭으로 서 있다. 하단 HUD는 단계별 진행, 생존 수, 오른쪽 적 3기(시즈 탱크·하이 템플러·고스트) 격퇴 수를 표시한다.

- **1단계(해동 전 피격 확인)**: 양쪽 부대가 태어난 직후 오른쪽 레이너의 종류 표에만 무적 비트를 켠다. 적 시즈 탱크가 양쪽 후열 2기씩을 모두 폭사시켜, 생성 뒤에 종류 표만 바꿔서는 아직 무적이 아님을 보여 준다.
- **2단계(스테이시스 세례와 핵·스톰)**: 양쪽 아비터가 전열 4기씩을 스테이시스로 얼린 뒤 시연 속도를 맞추기 위해 양쪽 타이머를 똑같이 `12`로 줄여 자연 만료를 기다린다. 적 고스트가 얼어붙은 양쪽 전열에 핵을 호출하고, 동시 해동 직후 종류 표의 무적 비트를 원판 `0`으로 되돌린 자리로 사이오닉 스톰과 핵폭탄이 함께 떨어진다.
- **3단계(생존과 반격)**: 왼쪽 4기는 전멸(`0/4`)하지만 오른쪽 4기는 무적이 남은 채 체력 40 그대로 걸어 나와 추가 스톰 속을 뚫고 오른쪽 적 3기를 모두 처치한다. `[J]`는 다시 실행, `[L]`은 대기 상태로 초기화한다.

## 개념
```
 ① 평범하게 생성 ── Units.dat 무적 비트(0x20000000) = 0 → 개체 무적 비트(0x04000000) = 0 (피격 가능)
     │
     ▼ 생성 뒤 1회 켜기 (armStasisBaptism)
 ② 종류 표만 켬 ── Units.dat[종류] |= 0x20000000 (이미 태어난 개체는 여전히 피격 가능)
     │
     ▼ 아비터 Stasis Field 시전
 ③ 동결 진입     ── 엔진이 개체 Status Flags |= 0x04000000 (임시 무적 부여) · Stasis Timer 설정
     │
     ▼ Stasis Timer 자연 만료(0 도달)
 ④ 해동 분기     ── 엔진이 Units.dat[종류] & 0x20000000 검사
                     0(왼쪽): 개체 무적 비트 지움 → 일반 상태로 복귀
                     1(오른쪽): 개체 무적 비트 제거 건너뜀 → 해동 뒤에도 무적 유지
     │
     ▼ 해동 직후 1회 끄기 (disarmStasisBaptism)
 ⑤ 종류 표 복원  ── Units.dat[종류] &= ~0x20000000 → 이후 생성 유닛과 체력바는 원판 유지
```

### ① 생성 시점과 해동 시점의 어긋남 — 종류 표 비트를 엔진이 읽는 순간
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

유닛이 실제로 무적인지 판정하는 칸은 개체별 [Status Flags](reference.md#cunit-dc)의 `0x04000000` 비트다. [Units.dat - Advanced Flags](reference.md#eud-664080)의 무적 특성 비트(`0x20000000`)는 생성 시 개체 비트를 복사할 때와, [Use Ability (Stasis Field)](reference.md#dat-orders-147)가 풀릴 때 두 곳에서 참조된다.
- 이미 태어난 유닛은 종류 표의 `0x20000000` 비트를 나중에 켜도 개체 비트가 바뀌지 않아 여전히 정상 피해를 받는다.
- 반대로 스테이시스에 얼면 엔진이 개체 무적 비트(`0x04000000`)를 직접 켜 두고, [Stasis Timer](reference.md#cunit-119)가 `0`으로 내려가 해동할 때 종류 표의 `0x20000000`이 꺼져 있는 경우에만 개체 무적을 지운다.
- 따라서 해동 순간에만 종류 표 비트를 켜 두면 개체 `Status Flags`를 트리거로 한 번도 쓰지 않고 엔진 스스로 해동 뒤 무적을 남겨 준다.

```eps
const UNIT_TRAIT_FLAGS = 0x664080;   // Units.dat - Advanced Flags (유닛 종류당 4B)
const TRAIT_INVINCIBLE = 0x20000000; // 종류 표 무적 특성 비트

function armStasisBaptism(uid) {     // 유닛 생성 뒤 1회 호출
    var addr = UNIT_TRAIT_FLAGS + uid * 4;
    dwwrite(addr, dwread(addr) | TRAIT_INVINCIBLE);
}

function disarmStasisBaptism(uid) {  // 해동 완료 직후 1회 호출해 원판 복원
    var addr = UNIT_TRAIT_FLAGS + uid * 4;
    dwwrite(addr, dwread(addr) & 0xDFFFFFFF);
}
```

### ② 대조군 분리와 해동 직후 원복
왼쪽 대조군([Terran Marine](reference.md#dat-units-0))과 오른쪽 실험군([Jim Raynor (Marine)](reference.md#dat-units-20))은 서로 다른 종류 ID를 써야 한쪽의 종류 표 비트만 켤 수 있다. 시연 시작 시 레이너의 [Units.dat - Max HP](reference.md#eud-662350)를 `40`, [Units.dat - Armor](reference.md#eud-65fec8)를 `0`으로 맞춰 해동 전 내구도를 똑같이 통일한다.
- 해동이 끝나자마자 `disarmStasisBaptism(20)`으로 종류 표 비트를 `0`으로 되돌려도, 이미 개체에 남은 `0x04000000` 비트는 지워지지 않는다.
- 그 직후 [Use Ability (Psionic Storm)](reference.md#dat-orders-142)([Psi Storm](reference.md#dat-weapons-84))과 [Nuclear Missile](reference.md#dat-weapons-31)이 동시에 떨어져 왼쪽 4기를 지워 버려도, 오른쪽 4기는 체력 `40` 그대로 살아남는다.

```eps
// 해동(Stasis Timer == 0) 뒤에도 개체 무적 비트(0x04000000)가 남았는지 확인
function hasPermanentInvincibility(u) {
    if (!isAliveUnit(u) || bread(u + 0x119) != 0) return 0;
    if ((dwread(u + 0xDC) & 0x04000000) != 0) return 1;
    return 0;
}
```

## 주의 사항
- **해제할 수 없는 절대 무적이 아니다.** 해동 이후 따로 해제하기 전까지 지속되는 개체 무적이며, 종류 표를 원복한 뒤에는 표준 `SetInvincibility(Disable)` 액션이나 비트 해제로 다시 지울 수 있다.
- **종류 표를 켠 채 새 유닛을 뽑으면 태어날 때부터 무적이 된다.** 반드시 살아 있는 유닛이 생성된 뒤에 `armStasisBaptism()`을 켜고, 해동이 끝나자마자 `disarmStasisBaptism()`으로 되돌린다.
- **같은 종류 ID를 쓰는 다른 플레이어 유닛도 함께 영향을 받는다.** 대조군을 둘 때는 시연처럼 마린(`0`)과 레이너(`20`)처럼 별도 유닛 ID를 나누어 쓴다. 두 ID는 반격 무기와 기본 능력치가 다르므로 내구도만 맞췄다.
- **시연에서는 연출 속도를 위해 스테이시스와 핵 대기 시간을 줄였다.** 원판 스테이시스 타이머 `131`이 적용된 뒤 양쪽 모두 `12`로 단축해 엔진의 정상 만료 경로를 태웠으며, HUD의 생존 수 표시와 별개로 최대 체력과 해동 뒤 무적 비트를 따로 집계한다.
- **멀티플레이에서도 동기화되어 동작한다.** 시연의 `[J]`·`[L]` 입력은 [Player Alliances](reference.md#game-e544) 빈 슬롯 패킷으로 모든 클라이언트에 같은 틱에 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
