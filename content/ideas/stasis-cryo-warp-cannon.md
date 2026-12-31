# 얼음 속에서 핵을 버티며 완공되는 포톤 캐논

> 포톤 캐논의 건물 비트를 스테이시스 명중 순간에만 잠깐 껐다 복원하면 소환 중인 캐논이 얼음에 갇힌다. 프로토스 건물 소환 오더는 동결 검사보다 먼저 실행되므로, 핵폭발을 무적으로 버티면서 얼음 안에서 완공까지 끝낸다.

![시연 영상](result/video.mp4)

## 영상 설명
설원 무대 왼쪽과 오른쪽에 프로브들이 포톤 캐논 4채씩(총 8채)을 동시에 소환하기 시작한다. 하단 HUD는 양쪽의 동결·생존 수와 오른쪽 대표 캐논 1채의 체력+보호막(최대 200)·건설 시간 진행률(%), 남은 적 수를 보여 준다.

- **동결 대조**: 양쪽 아비터가 소환 중인 캐논 위로 스테이시스 필드를 쏜다. 왼쪽은 원판 규칙대로 건물을 건너뛰어 0/4만 얼지만, 오른쪽은 스테이시스가 닿는 5틱 동안 건물 비트를 꺼 두어 4채 모두 무적 얼음에 갇힌 뒤 비트를 바로 복원한다.
- **핵폭발과 얼음 속 완공**: 양쪽 모두에 적 핵미사일이 동시에 떨어진다. 왼쪽 4채는 한 방에 증발하지만(`4→0`), 오른쪽 4채는 체력·보호막 감소 0으로 버티며 얼음 속에서 계속 자라 279틱에 완공된다. 뒤이은 사이오닉 스톰 세 발 동안에도 피해 없이 유지된다.
- **해동과 반격**: 완공 2틱 뒤 스테이시스 타이머를 `1`로 줄여 엔진 만료 처리로 289틱에 전원 해동시키자, 11틱 뒤(300틱)부터 사격을 시작해 달려든 적 마린 9기를 모두 소탕한다.

## 개념
```
 소환 시작 (오더 48: Building Is Constructed (Protoss))
     │
     ▼ 아비터 Stasis Field 명중 구간 (5틱)
 ① 건물 비트 임시 해제 ── Units.dat - Advanced Flags의 건물 비트(0x01)만 끔 → 4채 동결 + 무적(0x04000000)
     │                    4채 동결 확인 즉시 건물 비트 원판 복원
     ▼
 ② 동결 중 건설 지속   ── 주 오더 분기에서 오더 0·48·129·174는 행동 불가(Stasis) 검사보다 앞에서 실행
     │                    오더 48이 매 틱 Remaining Build Time 감소 + HP/실드 증가 → 얼음 속 완공
     ▼
 ③ 엔진 해동 및 반격   ── 완공 뒤 Stasis Timer = 1 설정 → 엔진 만료 처리로 무적 해제 → 자동 사격
```

### ① 건물 비트 5틱 해제 — 소환 중인 캐논을 얼린다
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md) · [상태이상 타이머와 행동 불가 조건](../../concepts/status-timers.md)

[Use Ability (Stasis Field)](ref:dat-orders-147)는 대상을 거를 때 개체의 완성 비트가 아니라 [Units.dat - Advanced Flags](ref:eud-664080)의 건물 비트(`0x01`)를 본다. 그래서 원판에서는 아직 소환 중인 [Protoss Photon Cannon](ref:dat-units-162)도 얼지 않는다.
- 프로브가 캐논을 모두 배치한 뒤 오른쪽 아비터가 스테이시스를 시전하는 시점에 `openForStasis()`로 캐논의 건물 비트(`0x01`)만 끈다.
- 스테이시스가 명중해 4채 모두 [Stasis Timer](ref:cunit-119)가 켜지고 [Status Flags](ref:cunit-dc)의 무적 비트(`0x04000000`)를 받으면(시연에서는 5틱 뒤, 최대 30틱 제한) `closeForStasis()`로 즉시 원판 건물 비트를 되돌린다.

```eps
const UID_CANNON     = 162;
const TRAITS         = 0x664080; // Units.dat - Advanced Flags (4B)
const TRAIT_BUILDING = 0x01;

function openForStasis() {       // 스테이시스 명중 직전 건물 비트 해제
    dwwrite(TRAITS + UID_CANNON * 4, savedTraits & 0xFFFFFFFE);
}

function closeForStasis() {      // 4채 동결 즉시 원판 복원
    dwwrite(TRAITS + UID_CANNON * 4, savedTraits);
}
```

### ② 동결 검사를 앞서는 프로토스 소환 오더 — 얼음 속에서 완공된다
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

엔진의 주 오더 처리기는 행동 불가(스테이시스·락다운·마엘스트롬) 검사를 하기 전에 네 가지 주 오더를 먼저 분기한다. [Die](ref:dat-orders-0), [Building Is Constructed (Protoss)](ref:dat-orders-48), [Nuke Track (Ghost)](ref:dat-orders-129), [Warp In (Unused)](ref:dat-orders-174)가 그 예외다.
- 소환 중인 캐논이 실행하는 오더가 바로 48번([Building Is Constructed (Protoss)](ref:dat-orders-48))이므로, 스테이시스에 얼어 있어도 매 틱 [Remaining Build Time](ref:cunit-ac)이 줄고 체력과 [Shield Points](ref:cunit-60)가 계속 차올라 완공 비트(`0x01`)까지 켜진다.
- 완공된 캐논은 동결 타이머가 남아 있는 동안 공격하지 못한다. 완공 2틱 뒤 `thaw()`로 [Stasis Timer](ref:cunit-119)를 `1`로 줄여 엔진 자체의 해동 경로를 타면 무적이 풀리고 곧 [Ground Weapon Cooldown](ref:cunit-55)이 돌며 자동 사격을 시작한다.

```eps
function thaw(u) {
    // 완공 비트(0x01)와 동결 상태를 확인한 뒤 타이머를 1로 줄여 엔진이 직접 해동하게 한다
    if ((dwread(u + 0xDC) & 1) != 0 && bread(u + 0x119) != 0) {
        bwrite(u + 0x119, 1);
    }
}
```

### ③ 핵과 스톰에 대한 방호 원리 차이
[Nuclear Missile](ref:dat-weapons-31)은 [Weapons.dat - Target Flags](ref:eud-657998)가 `0x03`이라 건물도 타격한다. 왼쪽 캐논 4채가 핵에 전멸한 반면 오른쪽 4채가 무피해로 버틴 것은 순전히 스테이시스 무적 덕분이다.
- 반면 [Psi Storm](ref:dat-weapons-84)은 표적 플래그(`0x53`)에 비건물 조건(`0x10`)이 들어 있다. 오른쪽 캐논은 동결 무적으로도 빠지지만, 건물 비트를 복원한 뒤에는 무적이 없어도 스톰 대상에서 제외된다.

## 주의 사항
- **동결 중 돌 수 있는 주 오더는 프로토스 건설 오더 하나만이 아니다.** 행동 불가 검사 앞에 놓인 주 오더는 `0`, `48`, `129`, `174` 네 가지이며, 이 가운데 프로토스 건물 소환을 진행하는 오더가 `48`이다.
- **건물 비트를 끈 채 오래 두면 안 된다.** 그 사이에 다른 포톤 캐논에 대한 건물 판정·스톰 판정·배치 판정이 모두 달라지므로, 동결을 확인하자마자 바로 원판 값으로 되돌린다.
- **시연에서는 연출 속도를 위해 건설·해동·전투 수치를 단축했다.** [Units.dat - Build Time](ref:eud-660428)을 원판 `750`에서 `186`으로, 캐논 지상 무기 쿨다운을 `22`에서 `8`로, 마린 체력을 `40`에서 `20`으로 조정했고, 완공 뒤 `thaw()`로 타이머를 `1`로 줄여 해동시켰다.
- **HUD의 체력과 진행률은 대표 캐논 한 채 기준이다.** `8 Photon Cannons`는 양쪽 배치 총수이며, `HP+shield`와 `built %`는 오른쪽 첫 캐논의 수치다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 비트 전환과 해동을 실행한다.** 전역 표와 유닛 타이머는 모두 동기 상태이므로 로컬 분기 안에서 바꾸지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
