# 건물과 공중 전함도 터뜨리는 브루들링

> 스폰 브루들링 무기의 표적 제한 2바이트를 지상·공중 허용으로 바꾸면 본진 건물, 공중 전함, 리버, 아콘, 벙커까지 한 발에 처치하고 브루들링을 생성한다. 명중 처리기에 건물·공중 제외 검사가 없어 표적 제한만 열면 그대로 동작한다.

![시연 영상](result/video.mp4)

## 영상 설명
사막 무대 왼쪽에 에너지 200을 채운 저그 퀸 7기, 오른쪽에 적 표적 7기(커맨드 센터, 배틀크루저, 인터셉터 8기를 실은 캐리어, 넥서스, 리버, 아콘, 마린 4명이 탄 벙커)가 배치된다. 하단 HUD는 현재 모드, 처치 표적 수(`Kills`), 누적 브루들링 생성 수(`Broodlings`)를 표시한다.

- `[K]` **원판 모드(`0x00B2`)**: 첫 퀸이 커맨드 센터에 스폰 브루들링을 찍지만 표적 조건에 걸려 거부된다.
- `[J]` **표적 제한 해제(`0x0003`)**: 2바이트를 바꾼 직후 퀸 7기가 각자 맡은 표적에 한 발씩 총 7회 시전한다. 커맨드 센터, 공중 배틀크루저·캐리어, 넥서스(체력 750·실드 750), 아콘, 리버, 벙커가 차례로 한 발씩 터지며 누적 14기의 브루들링이 생성된다.
- **벙커 붕괴 뒤 난전**: 벙커가 터지면서 안에 있던 마린 4기가 바깥으로 쏟아져 나오고, 생성된 브루들링 무리와 맞붙는다. `[L]`은 무대를 처음 배치로 되돌린다.

## 개념
```
 퀸 시전 (오더 121: Use Ability (Spawn Broodling))
     │
     ▼
 ① 표적 유효성 검사 ── 무적(0x04000000) 먼저 거부 → Weapons.dat - Target Flags 확인
     │                 원판 0x00B2 : 지상 + 비건물 + 비로봇 + (생체 또는 기계)
     │                 변경 0x0003 : 공중(0x01) + 지상(0x02) — 건물·로봇·공중·아콘 제한 해제
     ▼
 ② 명중 효과 7 진입 ── 발사자와 표적 유효성만 확인, 표적 종류별 배제 검사 없음
     │
     ▼
 ③ 브루들링 생성·처치 ── 비환영 표적이면 표적 좌표 부근에서 2회 생성 시도 후 표적 사망 처리
```

### ① 표적 제한 2바이트 — 원판이 막아 둔 다섯 갈래를 연다
→ 개념 카드: [무기 동작과 주문 오더 공격](../../concepts/spell-weapons.md)

[Use Ability (Spawn Broodling)](ref:dat-orders-121)은 시전 대상을 고를 때 [Spawn Broodlings](ref:dat-weapons-57)의 [Weapons.dat - Target Flags](ref:eud-657998)를 그대로 읽는다. 원판 값 `0x00B2`는 지상(`0x02`), 비건물(`0x10`), 비로봇(`0x20`), 생체 또는 기계(`0x80`) 네 조건을 묶어 놓은 비트다.
- 그래서 원판에서도 시즈 탱크 같은 비로봇 지상 기계는 표적이 되지만, [Terran Command Center](ref:dat-units-106)·[Protoss Nexus](ref:dat-units-154)·[Terran Bunker](ref:dat-units-125) 같은 건물, 배틀크루저·캐리어 같은 공중 유닛, 로봇 속성인 [Protoss Reaver](ref:dat-units-83), 생체도 기계도 아닌 순수 사이오닉 [Protoss Archon](ref:dat-units-68)은 모두 거부된다.
- 이 2바이트(`0x657A0A`)를 공중(`0x01`)과 지상(`0x02`)만 남긴 `0x0003`으로 덮으면 건물·공중·로봇·아콘 제한이 한꺼번에 풀린다.

```eps
const WEAPON_TARGET_FLAGS_BROODLING = 0x657A0A; // 0x657998 + 57 * 2 (2B)
const STOCK_TARGET_FLAGS            = 0x00B2;   // 지상 | 비건물 | 비로봇 | 생체/기계
const ALL_TARGET_FLAGS              = 0x0003;   // 공중 | 지상

function enableAllTargetBroodlings() {
    wwrite(WEAPON_TARGET_FLAGS_BROODLING, ALL_TARGET_FLAGS);
}

function restoreBroodlingTargetFlags() {
    wwrite(WEAPON_TARGET_FLAGS_BROODLING, STOCK_TARGET_FLAGS);
}
```

### ② 명중 처리기 — 종류 제한 없이 브루들링을 만들고 표적을 끝낸다
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

[Zerg Queen](ref:dat-units-45)이 발사한 탄이 명중하면 [Weapons.dat - Effect](ref:eud-6566f8) `7` 분기가 실행된다. 이 처리기는 발사자와 표적이 살아 있는지만 확인하고, 표적이 건물인지 공중인지 로봇인지 다시 거르지 않는다.
- 표적이 환영이 아니면 표적 좌표 주변(첫 후보 X·Y 각 `-2`픽셀, 다음 후보 `+4`픽셀)에서 [Zerg Broodling](ref:dat-units-40) 두 기의 생성을 차례로 시도한다. 공중 전함이나 건물 위에서도 아래 지면에 자리가 나면 그대로 생성되며, 시연에서는 7회 시전에 14회 생성이 모두 성공했다.
- 생성 시도가 끝나면 표적의 남은 체력이나 보호막과 관계없이 즉시 사망 처리를 부른다. 벙커가 터질 때는 일반 파괴와 똑같이 안에 타고 있던 마린 4기가 바깥으로 빠져나온다.

```eps
// 시연은 표적 제한 2바이트만 바꾸며, 나머지 로직은 읽기 전용 상태 집계다
function isAllTargetEnabled() {
    if (wread(WEAPON_TARGET_FLAGS_BROODLING) == ALL_TARGET_FLAGS) return 1;
    return 0;
}
```

## 주의 사항
- **무적 유닛과 빈 땅은 여전히 지정할 수 없다.** 표적 판정은 `Target Flags`보다 먼저 [Status Flags](ref:cunit-dc)의 무적 비트(`0x04000000`)를 검사해 거부하고, 지형 지정 비트(`0x40`)도 꺼져 있어 빈 땅에는 쏠 수 없다.
- **환영 표적이나 빈 공간이 없는 자리에서는 브루들링이 나오지 않을 수 있다.** 환영 표적은 생성 반복 자체를 건너뛰며, 일반 표적도 위치 보정이나 유닛 생성에 실패한 회차는 건너뛰고 표적만 처치된다.
- **단일 표적 주문이므로 표적마다 한 번씩 시전한다.** 시연에서도 퀸 7기가 7개 표적에 한 발씩 총 7회 시전했으며, HUD의 `Broodlings` 숫자는 현재 생존 수가 아니라 누적 생성 수(14기)다.
- **무기 표는 모든 플레이어의 퀸이 공유한다.** 특정 플레이어나 특정 상황에만 허용하려면 시전이 끝나자마자 `restoreBroodlingTargetFlags()`로 `0x00B2`를 복원한다.
- **멀티플레이에서도 동기화되어 동작한다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 [Player Alliances](ref:game-e544) 빈 슬롯 패킷으로 모든 클라이언트에 같은 프레임에 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
