# 파일런 전력망에 묶인 세 종족 기지와 벙커

## 영상 설명
세 장면을 서로 겹치지 않는 사막 무대에 두고 `[H]`·`[J]`·`[K]` 키로 전환한다. 중앙 파일런 주위에 테란 배럭·벙커(마린 4기 탑승), 저그 해처리, 프로토스 포톤 캐논 2기가 모여 있다.

- `[H]` **정전과 벙커의 역설**: 중앙 파일런이 파괴되자 배럭·해처리·벙커·캐논 2기(5채 모두)의 정전 비트가 켜진다. 캐논 사격과 배럭 마린 훈련이 멈추고 벙커 명령 버튼도 잠기지만, 정전된 벙커 안 마린 4기만은 몰려오는 적 8기를 향해 사격을 이어 가며 정리한다(HUD의 `Bunker Kills`는 정전 중 추적 적 사망 수 집계).
- `[J]` **세 종족 동시 복전**: 프로브가 꺼진 기지에 새 파일런을 지으면 5채의 정전 비트가 동시에 풀린다. 멈췄던 배럭이 마린 훈련을 마무리해 뽑아내고(시연에서는 잔여 시간을 24~44프레임으로 단축), 포톤 캐논이 다시 사격하며 잠겼던 벙커에서 마린 4기가 내린다.
- `[K]` **전기장 착륙장**: 공중 스타포트를 파일런 전력장 밖 사막에 내리려 하면 빨간 착륙 불가 격자가 뜨고, 푸른 파일런 전력장 안으로 옮기면 초록 격자가 열려 착륙한다.

## 개념
```
 ① 종족 + 전력 요구 패치 (배럭 111 · 스타포트 114 · 벙커 125 · 해처리 131)
    Group Flags 하위 3비트 → 프로토스(0x04)  +  Advanced Flags → RequiresPsi(0x00080000)
 ② 고인돌 방지 ── 배럭(266)·벙커(304)·해처리(70)의 Use Full Iscript = 0 (스타포트 319는 1 유지)
     │
     ├─ 파일런 파괴 ── 착지 + 프로토스 종족 + RequiresPsi 검사 통과 → 5채 모두 Unpowered(0x400)
     ├─ 벙커 역설   ── 탑승 마린은 숨김 목록에서 자기 오더 Guard (Bunker)(5)를 독립 실행 → 정전 중에도 사격
     └─ 스타포트 착륙 ── Land (Building)(71) 배치 검사에 전력 조건 적용 → 전력장 밖 빨간 격자 · 안 초록 격자
```

### ① 프로토스 종족 비트와 `RequiresPsi` — 두 조건이 함께 있어야 정전된다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [이미지와 iscript](concepts/iscript.md)

엔진의 기존 건물 전력 갱신 루틴은 착지 상태([Status Flags](reference.md#cunit-dc) `0x02`)와 **프로토스 종족 판정**을 먼저 확인한 뒤 전력 요구 비트를 검사한다. 그래서 `RequiresPsi` 한 비트만 켜서는 테란·저그 건물이 정전 루프에 들어가지 않는다.
- [Terran Barracks](reference.md#dat-units-111), [Terran Starport](reference.md#dat-units-114), [Terran Bunker](reference.md#dat-units-125), [Zerg Hatchery](reference.md#dat-units-131)의 [Units.dat - Group Flags](reference.md#eud-6637a0) 하위 3비트(`0x07`)를 프로토스(`0x04`)로 바꾸고(건물 `0x10`·공장 `0x20` 비트는 유지), [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x00080000`(RequiresPsi)을 켠다.
- 배럭·벙커에는 복전 애니메이션이 없고 해처리에는 정전·복전 애니메이션이 모두 없다. 그래서 생성 전에 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 [Hatchery](reference.md#dat-images-70)·[Barracks](reference.md#dat-images-266)·[Bunker](reference.md#dat-images-304)만 `0`으로 꺼 두어 고인돌 없이 정전·복전을 넘긴다. [Starport](reference.md#dat-images-319)는 착륙 애니메이션이 필요하므로 `1`을 유지한다.

```eps
function applyPowerGrid() {
    bwrite(UNIT_GROUP_FLAGS + UID_BARRACKS, (origGrpBrr & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_STARPORT, (origGrpStp & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_BUNKER,   (origGrpBnk & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_HATCHERY, (origGrpHat & ~RACE_MASK) | RACE_PROTOSS);

    dwwrite(UNIT_ADV_FLAGS + UID_BARRACKS * 4, origAdvBrr | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_STARPORT * 4, origAdvStp | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_BUNKER * 4,   origAdvBnk | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_HATCHERY * 4, origAdvHat | FLAG_REQ_PSI);

    bwrite(IMG_FULL_ISCRIPT + IMG_HATCHERY, 0);
    bwrite(IMG_FULL_ISCRIPT + IMG_BARRACKS, 0);
    bwrite(IMG_FULL_ISCRIPT + IMG_BUNKER,   0);
}
```

### ② 정전 벙커의 역설과 전기장 착륙장
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

파일런이 터지면 5채 모두 [Status Flags](reference.md#cunit-dc)의 정전 비트(`0x00000400`)가 켜져, [Protoss Photon Cannon](reference.md#dat-units-162)의 무기 발사와 [Terran Barracks](reference.md#dat-units-111)의 [Unit beingBuilt](reference.md#cunit-ec) 진행([Remaining Build Time](reference.md#cunit-ac))이 즉시 멈추고 벙커의 내리기 버튼도 잠긴다.
- 그러나 [Move/Enter Transport](reference.md#dat-orders-92)로 벙커에 탑승한 마린 4기는 활성 건물 오더가 아니라 [Hidden Unit List Head](reference.md#eud-628428)(숨김 목록)에서 각자 [Guard (Bunker)](reference.md#dat-orders-5) 오더를 돌린다. 이 루틴은 벙커의 정전 비트를 검사하지 않으므로, 정전된 벙커 안에서도 마린의 [Ground Weapon Cooldown](reference.md#cunit-55)이 올라가며 적을 쏜다.
- 공중 [Terran Starport](reference.md#dat-units-114)는 [Land (Building)](reference.md#dat-orders-71) 착륙 배치 검사가 `RequiresPsi`를 확인하므로, 파일런 전기장 밖에서는 빨간 격자로 착륙이 거부되고 전기장 안에서만 초록 격자가 열려 착륙한다.

## 주의 사항
- **`Use Full Iscript = 0`은 반드시 해당 건물을 생성하기 전에 적용한다.** 이미 만들어진 건물 이미지에는 생성 시점의 플래그가 복사되어 있어, 나중에 끄면 정전·복전 순간 고인돌이 뜰 수 있다.
- **종족 비트를 프로토스로 바꾼 4종 건물은 전원 검사뿐 아니라 종족 판정 전반이 프로토스로 읽힌다.** 외형과 유닛 ID는 세 종족이지만 종족 조건 트리거나 UI 판정이 달라질 수 있으므로 필요 시 `restoreStock()`으로 원복한다.
- **정전 벙커는 내리기·자극제 등 건물 명령은 잠기지만 탑승 보병의 자동 사격만 유지된다.** 탑승 병력을 다시 내리려면 파일런으로 전력을 복구해야 한다.
- **세 장면의 전환 키(`[H]`·`[J]`·`[K]`)는 동맹 패킷으로 동기화했다.** 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 [Player Alliances](reference.md#game-e544) 미사용 칸 패킷(`0x0E`)으로 전달하므로 멀티플레이에서도 DAT 패치와 장면 전환이 같은 프레임에 맞물린다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
