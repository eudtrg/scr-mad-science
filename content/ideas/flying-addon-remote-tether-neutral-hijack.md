# 하늘로 날린 부속 건물의 원격 중립화

> 사이언스 퍼실리티·팩토리·감염된 커맨드 센터에 부속 건물 속성을 붙여 본진과 연결한다. 도킹해 파란 아군이 된 뒤 8~9타일 밖 하늘로 날아가도, 왼쪽 본진이 이륙하는 순간 원격으로 중립화되어 제자리에 멈춘다.

![시연 영상](result/video.mp4)

## 영상 설명
설원 무대에 네 가지 시연 모드가 준비된다. 왼쪽 파란 본진 건물(스타포트·배럭·커맨드 센터) 옆에 붉은 중립 상태의 대형 비행 건물(사이언스 퍼실리티·팩토리·감염된 커맨드 센터)이 배치되며, 하단 HUD는 도킹·비행 거리(`Dist`·`Range`)·원격 중립화 상태와 모드 키(`[H]`·`[J]`·`[K]`·`[L]`)를 표시한다.

- `[H]` **스타포트 + 사이언스 퍼실리티**: 떠 있던 파란 스타포트가 붉은 중립 사이언스 퍼실리티 왼쪽에 착륙하면 즉시 도킹되어 파란 아군으로 편입된다. 사이언스 퍼실리티를 이륙시켜 동쪽으로 약 8.5타일 이상(부모로부터 10타일 이상) 날려 보낸 뒤, 왼쪽 스타포트를 이륙시키는 순간 먼 하늘의 사이언스 퍼실리티가 원격으로 중립화(붉은색 표시)되며 공중에 멈춘다.
- `[J]` **배럭 + 팩토리 / `[K]` 커맨드 센터 + 감염된 커맨드 센터**: 원래 부속 건물이 없는 배럭에 팩토리를, 커맨드 센터에 감염된 커맨드 센터를 붙여 같은 착륙 도킹과 원거리 이륙 중립화를 확인한다.
- `[L]` **3종 동시 원격 도미노**: 세 본체와 세 대형 부속 건물을 차례로 연결해 동쪽 하늘로 날려 둔 뒤, 왼쪽의 파란 본진 세 채를 하나씩 이륙시킬 때마다 12타일 넘게 떨어진 공중 건물 세 채가 차례대로 원격 중립화된다.

## 개념
```
 비행 가능 대형 건물 3종 (사이언스 퍼실리티 116 · 팩토리 113 · 감염된 커맨드 센터 130)
        │
 ① 종류당 3개 필드 설정 (논리 쓰기 폭 4+4+2 = 10바이트)
   • Advanced Flags (4B): 부속 건물 비트(0x02) 추가
   • Addon Placement (4B): (+128, 0)px = (+4, 0)타일
   • Dat Requirement Offset (2B): 부모 지정 (스타포트 305 · 배럭 2 · 커맨드 센터 257)
        │
        ▼ 중립 자식 옆에 지정 부모 착륙 (단독) 또는 생성 (피날레)
 ② 도킹·이륙 비행 ── 부모↔자식 연결 · 소유권 P1 편입 · 자식이 이륙해 8~9타일 동쪽 비행
        │
        ▼ 왼쪽 부모 이륙 (오더 72) ── 거리 검사 없이 연결된 자식 포인터를 즉시 P12 중립화
 ③ 원격 중립화    ── 소유자 P12(11) 전환 · 연결 해제 · 이후 공중 정지 (무대가 빨간색 재표시)
```

### ① 비행 가능 건물에 부속 건물 속성과 부모 짝 붙이기
→ 개념 카드: [탑승 칸과 보조 유닛](../../concepts/transport-and-subunits.md) · [유닛 상태와 특성 플래그](../../concepts/unit-flags.md) · [요구 조건 표](../../concepts/unit-reqs.md)

[Terran Science Facility](ref:dat-units-116), [Terran Factory](ref:dat-units-113), [Infested Command Center](ref:dat-units-130)는 모두 비행 건물 속성(`0x20`)을 원래 갖고 있다(감염된 커맨드 센터의 종족 그룹은 저그 `0x31`이다). 여기에 세 필드를 설정하면(종류당 논리 쓰기 폭 `4+4+2 = 10`바이트, 세 종류 합계 30바이트) 중립 대형 건물을 원판 애드온처럼 도킹시킬 수 있다.
- [Units.dat - Advanced Flags](ref:eud-664080)에 부속 건물 비트(`0x02`)를 켜고, [Units.dat - Addon Placement](ref:eud-6626e0)에 `(+128, 0)`픽셀(`+4, 0`타일)을 적는다.
- [Units.dat - Dat Requirement Offset](ref:eud-660a70)에 각각 [Terran Starport](ref:dat-units-114)(`305`), [Terran Barracks](ref:dat-units-111)(`2`), [Terran Command Center](ref:dat-units-106)(`257`)를 부모로 연결하고, 엔진 지연 초기화 뒤에도 값이 유지되도록 `syncReqTable()`로 확인한다.

```eps
function enableAddonTether() {
    saveStaticOriginals();
    dwwrite(ADDR_FLAGS_BASE + UID_INFESTED_CC * 4, origFlags130 | FLAG_ADDON); // 4B: 0x02
    dwwrite(ADDR_FLAGS_BASE + UID_FACTORY * 4,     origFlags113 | FLAG_ADDON);
    dwwrite(ADDR_FLAGS_BASE + UID_SCI_FAC * 4,     origFlags116 | FLAG_ADDON);
    dwwrite(ADDR_ADDON_POS_BASE + (UID_INFESTED_CC - 106) * 4, ADDON_POS_4X0); // 4B: (+128, 0)
    dwwrite(ADDR_ADDON_POS_BASE + (UID_FACTORY - 106) * 4,     ADDON_POS_4X0);
    dwwrite(ADDR_ADDON_POS_BASE + (UID_SCI_FAC - 106) * 4,     ADDON_POS_4X0);
    active = 1;
    syncReqTable();
    writeReqOverrides();                                                       // 2B: 부모 요구 오프셋
}
```

### ② 착륙·생성 도킹과 거리 검사 없는 이륙 중립화
단독 모드(`[H]`·`[J]`·`[K]`)에서는 파란 부모가 중립 자식 왼쪽에 착륙할 때, 3종 피날레(`[L]`)에서는 중립 자식을 먼저 둔 뒤 부모를 생성할 때 엔진의 동일한 애드온 탐색·연결 처리가 실행된다. 도킹이 성립하면 중립 자식은 파란 아군(P1)으로 소유권이 넘어가고 부모와 연결된다.
- 부속 건물도 비행 속성을 유지하므로, 연결된 채로 [Lift Off (Building)](ref:dat-orders-72) → [Is Lifting Off](ref:dat-orders-74)을 거쳐 동쪽 하늘로 날려 보낼 수 있다(단독 모드 출발점 기준 `+272`픽셀 이상, 피날레 목표 기준 부모로부터 `390~408`픽셀 이격).
- 이후 왼쪽 부모 건물이 이륙할 때 엔진은 자식과의 거리를 전혀 검사하지 않고, 저장된 애드온 포인터를 곧장 따라가 자식의 [Player ID](ref:cunit-4c)를 중립 P12(`11`)로 넘기고 연결을 끊는다. 중립화된 공중 건물은 조종권을 잃고 이후 제자리에 멈춘다.

### ③ 중립 변색 표시가 따로 필요한 이유
엔진이 유닛 소유자를 P12(`11`)로 바꿀 때는 플레이어 번호가 8 이상이라 스프라이트 팀색 갱신을 건너뛴다. 그래서 소유권 중립화 자체는 엔진이 처리하되, 무대의 `syncNeutralSpriteColor()`가 `owner == 11`을 확인한 직후에 한해 [Sprite](ref:cunit-0c)의 [Player ID](ref:csprite-0a)를 빨강 슬롯(`1`)으로 다시 써 주어 파랑→빨강 변화를 화면에서 또렷하게 보여 준다.

## 주의 사항
- **3종 모두 비행 가능 건물이지만 감염된 커맨드 센터의 종족 그룹은 저그다.** 세 종류 모두 [Status Flags](ref:cunit-dc)의 지상·공중 전환과 이륙이 동작하지만, 감염된 커맨드 센터는 테란이 아닌 저그 그룹 판정을 받는다.
- **부모를 지우기 전에 연결을 정리하거나 부모부터 제거한다.** 도킹된 상태에서 자식을 먼저 지우면 연결 포인터가 꼬일 수 있으므로, `clearArena()`처럼 테더 속성을 복원하고 부모 건물부터 먼저 제거한다.
- **HUD의 거리 수치는 출발점 기준 동쪽 이동량이다.** `Range`·`Dist`로 표시되는 `addonDx`는 부속 건물 시작 X(`928`)에서 동쪽으로 이동한 최대치이며, 부모 건물 중심과의 수평 간격은 여기에 도킹 간격 `128`픽셀이 더해진 거리다.
- **멀티플레이에서는 표 패치와 `syncReqTable()`을 전원이 같은 프레임에 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 전환은 [Virtual Key Array](ref:eud-596a18) 입력을 동맹 패킷으로 동기 전달하며, [Main Order ID](ref:cunit-4d) 이륙 명령과 원격 중립화는 동기 상태다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
