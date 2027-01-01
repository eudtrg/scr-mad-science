# 퀸이 공중 커맨드 센터를 감염해 만드는 모선

## 영상 설명
우주 플랫폼의 두 섬 사이에 협곡이 놓여 있다. 왼쪽 섬 위에는 저그 퀸과 체력이 `430 / 1500`으로 불타며 이륙한 적 테란 커맨드 센터가 떠 있고, 각 키를 누를 때마다 무대를 새로 세워 네 가지 감염 결과를 차례로 시연한다. 하단 HUD는 현재 변신 종류, 체력·보호막·에너지, 격납고·처치·리콜 수를 표시한다.

- `[H]` **캐리어(`72`)**: 공중 커맨드 센터를 감염시킨 뒤 12프레임 후 인터셉터 8기를 채우면, 하늘에 뜬 커맨드 센터에서 인터셉터 최대 8기가 쏟아져 나와 협곡 너머 적 마린 6기와 벙커 1채를 공격한다.
- `[J]` **다크 아콘(`63`)**: 새 공중 커맨드 센터를 감염시키고 에너지를 채운 뒤 마인드 컨트롤을 써서 협곡 동쪽의 적 배틀크루저를 아군으로 빼앗는다.
- `[K]` **아비터(`71`)**: 새 공중 커맨드 센터를 감염시키고 에너지를 채운 뒤 리콜을 시전해 협곡 건너편 아군 시즈 탱크 2기와 질럿 4기(`6/6`)를 한 번에 데려온다.
- `[L]` **원판 복원(`130`)**: 감염 결과와 건설 덧그림을 원판 값으로 되돌려 일반 감염된 커맨드 센터로 변신하는 대조 라운드를 보여 준다.

## 개념
```
 퀸 감염 대상 검사 ── 완료 비트(0x01) + Unit Type == 106 + HP < 50% (착지 여부 미검사 → 공중 통과)
        │
        ▼ 6바이트 DAT 패치
 ① Units.dat - Infestation Unit (2B)         ── 130 → 72(캐리어) / 63(다크 아콘) / 71(아비터)
 ② Units.dat - Construction Animation (4B)   ── 0 → 999 (감염 추가 건설 덧그림 생략)
        │
        ▼ 감염 완료 (유닛 종류·소유권·체력·보호막 전환, 공중 상태 유지)
 ③ 건물 공용 칸 16B 초기화 (+0xC0..+0xCF = 0) ── 잔여 기술(44)·업그레이드(61) 값 제거로 격납고 크래시 방지
        │
        ▼ 각 라운드 능력 준비 (캐리어: 12프레임 뒤 인터셉터 8기 / 다크 아콘·아비터: 에너지 충전)
```

### ① 공중 커맨드 센터 감염과 6바이트 DAT 전환
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

퀸의 감염 대상 검사는 완료 비트([Status Flags](reference.md#cunit-dc) `0x01`), [Unit Type](reference.md#cunit-64)이 커맨드 센터(`106`)인지, 그리고 정수 체력 비율이 50% 미만인지만 확인하며 착지 비트(`0x02`)는 묻지 않는다. 그래서 오더 72([Lift Off (Building)](reference.md#dat-orders-72))·오더 74([Is Lifting Off](reference.md#dat-orders-74))로 공중에 뜬 불타는 커맨드 센터(`430 / 1500 HP`)도 오더 15([Building Is Being Infested](reference.md#dat-orders-15))에 들어간다.
- [Units.dat - Infestation Unit](reference.md#eud-664980)(2바이트)의 기본값 `130`(감염된 커맨드 센터)을 `72`(캐리어), `63`(다크 아콘), `71`(아비터) 중 하나로 바꾸면 감염 완료 순간 엔진이 대상의 [Unit Type](reference.md#cunit-64)과 소유권, 체력·보호막을 그 프로토스 유닛으로 직접 바꾼다.
- 동시에 결과 유닛의 [Units.dat - Construction Animation](reference.md#eud-6610b0)(4바이트)을 원판 `0`(스커지 이미지)에서 `999`로 바꿔 두면 감염 완료 때 추가 건설 덧그림을 붙이지 않고 공중 상태를 유지한 채 프로토스 유닛 기능을 얻는다.

```eps
function setInfestMorph(targetUid) {
    saveStock();
    restoreStock();
    if (targetUid == UID_INFESTED_CC) return 1;
    wwrite(UNITS_INFEST_CC, targetUid);                         // 0x664980 (2B)
    dwwrite(UNITS_CONSTRUCT_BASE + targetUid * 4, 999);         // 0x6610B0 + uid*4 (4B)
    return 1;
}
```

### ② 건물 공용 칸 정리와 격납고·에너지 준비
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

커맨드 센터 같은 건물은 내부 공용 칸(`+0xC0..+0xCF`)에 연구 기술 없음(`44`)과 업그레이드 없음(`61`)을 저장해 둔다. 이 위치는 캐리어의 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)·[Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9)와 정확히 겹친다.
- 그대로 캐리어로 변신하면 격납고에 `44 + 61 = 105`기가 찬 것으로 계산되어 인터셉터 생산이 막히고, 파괴될 때 빈 포인터 정리로 크래시가 난다. 감염 완료 프레임에 `clearInfestedHangarUnion()`으로 16바이트를 한 번 `0`으로 비워 주어야 안전하다.
- 감염 직후에는 탄약이나 마력이 자동으로 채워지지 않는다. 시연에서는 다크 아콘(`63`)과 아비터(`71`)에 `ModifyUnitEnergy(100)`로 [Energy](reference.md#cunit-a2)를 `200`까지 채워 오더 182([Use Ability (Mind Control)](reference.md#dat-orders-182))·오더 137([Use Ability (Recall)](reference.md#dat-orders-137))을 바로 쓰게 하고, 캐리어(`72`)는 감염 뒤 12프레임 시점에 `ModifyUnitHangarCount(8)`로 인터셉터 8기를 채운다.

```eps
// 감염 완료 직후 건물 공용 칸(+0xC0..+0xCF) 16바이트를 0으로 정리
function clearInfestedHangarUnion(u) {
    if (u == 0) return 0;
    dwwrite(u + 0xC0, 0);
    dwwrite(u + 0xC4, 0);
    dwwrite(u + 0xC8, 0);
    dwwrite(u + 0xCC, 0);
    return 1;
}
```

## 주의 사항
- **같은 커맨드 센터 한 채를 연달아 재감염할 수는 없다.** 감염으로 [Unit Type](reference.md#cunit-64)이 `106`에서 벗어나면 퀸의 원판 감염 대상 검사를 통과하지 못하므로, 시연에서는 키를 바꿀 때마다 새 퀸과 새 커맨드 센터로 라운드를 새로 구성한다.
- **비건물 유닛으로 감염시킨 직후 공용 칸 16바이트를 반드시 비운다.** 특히 캐리어나 리버로 바꿀 때 건물의 `44`·`61` 잔여값을 지우지 않으면 격납고 수 오버플로와 사망 크래시가 생긴다.
- **감염 결과와 건설 덧그림은 전역 표다.** 다른 플레이어의 커맨드 센터 감염이나 같은 종류 유닛에도 적용되므로, 원판으로 돌리려면 `restoreStock()`으로 저장한 6바이트를 복원한다.
- **DAT 패치와 라운드 전환은 동기 구간에서 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 키는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 P7·P8·P9 [Player Alliances](reference.md#game-e544) 비트로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
