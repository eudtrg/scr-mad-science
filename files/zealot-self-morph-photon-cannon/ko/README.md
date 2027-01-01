# 포톤 캐논으로 변태하는 질럿

## 영상 설명
왼쪽은 저그 마감만 둔 대조 구역, 오른쪽은 프로토스 워프 마감으로 넘긴 구역이다. 양쪽 모두 질럿 3기와 위쪽 대기 저글링 9기가 배치되고, 하단 HUD는 양쪽의 질럿·고치·완공 캐논 수와 남은 저글링 수를 표시한다.

- **왼쪽 (저그 마감만 사용)**: 질럿 3기가 초록 배치 격자로 찍은 자리로 달려가 작은 저그 고치로 변태한다. 완공은 되지만 점막이 남고, 저글링이 덮쳐 첫 사격을 쏠 때까지 캐논 몸체가 보이지 않았다.
- **오른쪽 (프로토스 워프 마감)**: 똑같은 명령으로 질럿 3기가 고치가 된 뒤, 다 자라는 프레임에 프로토스 워프 빛과 함께 멀쩡한 포톤 캐논 3채(`100` HP)로 완공된다. 직후 덮친 저글링 9기를 모두 격퇴한다.
- `[K]` **저글링 공격** / `[L]` **초기화**: 저글링을 바로 돌격시키거나 양쪽 구역을 처음 상태로 되돌린다.

## 개념
```
 ① 명령 카드 & 요구 조건 열기
    질럿(65) 명령 카드에 캐논(162) 저그 건설 버튼 추가 + 캐논·오더 25 요구 조건 해제
    캐논 건설 그림 = 105(작은 저그 고치), 캐논 전력 요구 비트(0x80000) 해제
         │
         ▼ 드론 건설 경로 (25 → 70 → 26): 광물 150 지불, 인구 반납, 질럿 슬롯이 캐논으로 전환
 ② 고치 성장 (오더 45, Zerg Build Self)
    ├── 왼쪽 그대로 마감 → 없는 애니메이션 15 요청 + 저그 마감 타일 처리
    └── 오른쪽 단계 5 포착 → 오더 48(프로토스 워프) 단계 1 + 신호 1로 인계 → 워프 빛과 함께 완공
```

### ① 드론 건설 경로 열기 — 명령 카드와 두 요구 조건 표
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

드론의 건물 변태 경로([Drone Start Mutate](reference.md#dat-orders-25) → [Land (Drone)](reference.md#dat-orders-70) → [Drone Mutate](reference.md#dat-orders-26))는 실행 유닛이 드론인지 직접 막지 않고 요구 조건 표에서만 제한한다.
- 질럿(`65`)의 [s_button Offset](reference.md#eud-5187e8) 명령 카드를 빈 영웅 슬롯으로 복사해 포톤 캐논(`162`) 저그 건설 버튼을 붙이고 [Current Button Set](reference.md#eud-68c14c)을 `0xFFFF`로 갱신한다.
- [Unit Reqs data](reference.md#eud-514178)·[Units.dat - Dat Requirement Offset](reference.md#eud-660a70)에서 캐논의 조건을 비우고, [Order Req Data](reference.md#eud-514cf8)·[Orders.dat - Dat Requirement Offset](reference.md#eud-665580)에서 오더 25의 조건을 비운다.
- 추가로 캐논의 [Units.dat - Advanced Flags](reference.md#eud-664080)에서 전력 요구 비트(`0x80000`)를 끄면 파일런 없이도 배치와 사격이 열린다. 명령을 받은 질럿은 광물 150을 내고 [Protoss Psi Used](reference.md#game-31a4) 인구를 반납한 뒤 자기 유닛 칸 그대로 포톤 캐논이 된다.

```eps
// 명령 카드 확장, 건설 그림(105), 전력 해제, 두 요구 조건 열기 (tech.eps)
makeCard();
dwwrite(BUILD_PICTURE + UID_CANNON * 4, PIC_COCOON);                      // 0x6610B0 = 105
dwwrite(UNIT_FLAGS + UID_CANNON * 4, oldFlags & (0xFFFFFFFF - 0x80000)); // 0x664080
wwrite(REQ_START + UID_CANNON * 2, REQ_NONE);                            // 0x660A70
wwrite(ORD_REQ_START + ORD_BUILD * 2, ORD_REQ_NONE);                     // 0x665580 + 25*2
```

### ② 고치 그림과 워프 마감 — 오더 45 상태 5에서 오더 48 상태 1로 인계
→ 개념 카드: [현재 오더](concepts/current-order.md) · [이미지와 iscript](concepts/iscript.md)

원판 포톤 캐논의 [Units.dat - Construction Animation](reference.md#eud-6610b0)은 `0`이라 변태 중 그릴 그림이 없다. 여기에 크립·성큰 콜로니가 쓰는 작은 고치 이미지 `105`를 넣으면 변태 과정이 고치로 그려진다.
- 고치가 자라는 [Zerg Build Self](reference.md#dat-orders-45)를 끝까지 두면 저그 마감 루틴이 캐논에 없는 애니메이션 15를 부르고 저그 마감 타일 처리를 탄다.
- 오른쪽 구역은 `stepCannons()`가 매 프레임 감시하다가 [Main Order State](reference.md#cunit-4e)가 `5`에 닿는 그 프레임에 [Main Order ID](reference.md#cunit-4d)를 [Building Is Constructed (Protoss)](reference.md#dat-orders-48), [Main Order State](reference.md#cunit-4e)를 `1`, [Order Signal](reference.md#cunit-4f)에 `1`을 세워 넘긴다. 프로토스 워프 마감 루틴이 새 캐논 그림과 워프 빛을 재생하며 완공하고 [Status Flags](reference.md#cunit-dc) 완성 비트를 켠다.

```eps
// 매 프레임 호출: 오더 45 단계 5를 포착해 프로토스 워프(48/1)로 넘긴다 (tech.eps)
function stepCannons() {
    for (var i = 0; i < MAX_WATCHED; i++) {
        var u = watched[i];
        if (u == 0) continue;
        var t = typeOf(u);
        if (t == UID_ZEALOT) continue;
        if (t != UID_CANNON) { watched[i] = 0; continue; }
        if (bread(u + 0x4D) != ORD_MORPH || bread(u + 0x4E) != STEP_TIME_UP) continue;
        bwrite(u + 0x4D, ORD_WARPIN);                   // 48
        bwrite(u + 0x4E, STEP_WARP_FLASH);              // 1
        bwrite(u + 0x4F, bread(u + 0x4F) | SIGNAL_NEXT);// 1
        watched[i] = 0;
        finished += 1;
    }
}
```

### ③ 요구 조건 색인 선채움과 시연 수치
엔진은 처음 요구 조건을 조회할 때 두 오프셋 표를 한꺼번에 채운다. `enable()`은 `fillIndex()`로 색인을 먼저 채운 뒤 원래 값을 저장하고 고쳐, 이후 게임이 수정값을 덮어쓰지 않게 막는다.
- 시연 맵(`stage.eps`)은 짧은 영상에 맞추려고 캐논의 [Units.dat - Build Time](reference.md#eud-660428)을 `750`에서 `45`로 줄이고, [Units.dat - Ground Weapon](reference.md#eud-6636b8)(무기 `80`)의 [Weapons.dat - Maximum Range](reference.md#eud-657470)만 `224px`(7타일)에서 `96px`(3타일)로 좁혀 좌우 구역이 서로 쏘지 않게 맞췄다.

## 주의 사항
- **건설 그림(`105`)과 전력 요구 해제(`0x80000`)는 맵 안의 모든 포톤 캐논에 적용된다.** 이 설정이 켜진 동안 프로브가 일반 포톤 캐논을 함께 짓지 않게 분리하고, 끝나면 `disable()`로 원복한다.
- **질럿 변태에도 광물 150이 든다.** 파일런과 프로브 없이 짓지만 캐논 가격과 지형 배치 검사는 원판 그대로 적용되며, 변태를 시작할 때 질럿의 사용 인구가 반납된다.
- **명령은 질럿 한 기씩 주고 `stepCannons()`는 매 프레임 실행한다.** 오더 45의 상태 `5`를 한 프레임이라도 놓치면 저그 마감으로 넘어가므로 빠짐없이 감시한다.
- **동기 구간에서 실행한다.** 표 변경과 워프 인계는 모든 플레이어가 같은 프레임에 실행한다. 시연의 `[K]`·`[L]` 키만 [Virtual Key Array](reference.md#eud-596a18)를 읽는 싱글 체험용이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
