# 광물과 가스를 직접 캐는 전투 일꾼 드라군

## 영상 설명
사막 무대 중앙에 넥서스 1채, 서쪽에 미네랄 4덩이, 동쪽에 어시밀레이터 1채가 배치되고, 프로브 없이 드라군 6기(서쪽 3기·동쪽 3기)가 대기한다. 하단 HUD는 플레이어 광물·가스 잔량과 프로브 수(`Probes: 0`), 조작 키(`[J]`·`[K]`·`[L]`)를 표시한다.

- **직접 선택과 채광**: 드라군을 드래그하거나 클릭해 미네랄과 어시밀레이터에 우클릭하면 프로브처럼 채취 명령을 받는다. 광물을 캘 때는 파란 광물 덩어리를 등에 얹어 넥서스로 나르고, 가스를 캘 때는 어시밀레이터 안으로 들어갔다 초록 가스통을 들고 나와 반납한다.
- `[K]` **자동 채광**: 서쪽 드라군 3기는 미네랄, 동쪽 3기는 어시밀레이터로 자동 투입되어 광물과 가스가 동시에 쌓인다.
- `[J]` **적 습격**: 적 마린 3기가 채광 구역으로 들이닥치면 보조 유닛이 적을 겨냥해 광자탄으로 응사하며 마린을 쓰러뜨린다.
- `[L]` **초기화**: 자원과 유닛을 비우고 드라군 6기 초기 배치로 되돌린다.

## 개념
```
 드라군(66) 1기 = 숨긴 채광 본체 (uid 66) + 네 발 보행·전투 보조 몸체 (uid 4)
        │
 ① 본체 (uid 66) ── 일꾼·영구 은폐 플래그 · 우클릭 채취 · 프로브 명령 5버튼 · 높이 5
        │            └─ 프로브 flingy(42) → 드라군 스프라이트(191) → 이미지 260 (특수 좌표표 267 + 프로브 iscript 156)
        ▼
 ② 보조 (uid 4)  ── 드라군 본래 이미지(122)·iscript(153) · 높이 4 · 광자탄(무기 66) 장착
        │            └─ 생성 직후 보조 유닛의 은폐 비트(0x300)만 해제해 자동 사격 유지
        ▼
 ③ 시각 분리     ── 본체(260)·그림자(138)는 은폐 시 미표시 · 드라군(122)과 광물·가스 덩어리는 불투명 그리기(1)
```

### ① 본체와 보조 유닛을 나누는 까닭
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [이미지와 iscript](concepts/iscript.md)

원판 [Protoss Dragoon](reference.md#dat-units-66)의 [Dragoon](reference.md#dat-images-122) 이미지는 광물·가스 덩어리를 매달 특수 좌표표가 비어 있고(`0`), 스크립트 `153`의 채광 동작 슬롯(`15`)도 비어 있다. 본체 스크립트를 프로브 스크립트(`156`)로 덮어쓰기만 하면 네 발 보행 동작이 사라지므로, 채광 본체와 외형·전투 몸체를 둘로 나눈다.
- 본체(`66`)는 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)를 프로브(`42`), [Units.dat - Subunit 1](reference.md#eud-6607c0)을 [Goliath Turret](reference.md#dat-units-4)(`4`), [Units.dat - Elevation Level](reference.md#eud-663150)을 `5`로 바꾼다. [Flingy.dat - Sprite](reference.md#eud-6ca318)와 [Sprites.dat - Image](reference.md#eud-666160)를 거쳐 드라군 선택원이 남는 스프라이트 `191`에 특수 좌표표 `267`을 가진 [Science Vessel (Base)](reference.md#dat-images-260) 이미지와 프로브 [Images.dat - Iscript ID](reference.md#eud-66ec48)(`156`)를 연결한다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)에 일꾼(`0x08`)과 영구 은폐(`0x00400000`)를 더하고, [Units.dat - Right-click Action](reference.md#eud-662098)을 채취(`4`)로 바꾼다. [s_button Offset](reference.md#eud-5187e8)에서 [Protoss Probe](reference.md#dat-units-64) 버튼 배열의 앞 5칸(이동·정지·공격·채취·반납)만 빌려 쓰고 [Current Button Set](reference.md#eud-68c14c)을 갱신한다.

```eps
// 본체(66)는 채광 담당, 보조 유닛(4)은 드라군 외형·광자탄 전투 담당으로 분리한다
bwrite(UNITS_FLINGY + UID_DRAGOON, FLINGY_PROBE);
wwrite(UNITS_SUBUNIT1 + UID_DRAGOON * 2, UID_SUBUNIT_BODY);
bwrite(UNITS_ELEVATION + UID_DRAGOON, 5);                     // 자원 덩어리를 드라군 위에 표시
dwwrite(UNITS_FLAGS + UID_DRAGOON * 4, bakDrgFlags | FLAG_WORKER | FLAG_PERM_CLOAK);
bwrite(UNITS_RCLICK + UID_DRAGOON, RCLICK_HARVEST);
bwrite(UNITS_GND_WPN + UID_SUBUNIT_BODY, WPN_PHASE_DISR);     // 광자탄을 보조 유닛으로 이관
bwrite(UNITS_AIR_WPN + UID_SUBUNIT_BODY, WPN_PHASE_DISR);
```

### ② 네 발 보행·은폐 분리와 가스 건물 출입
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [명령 카드](concepts/button-set.md)

보조 유닛(`4`)의 스프라이트 `233`에 원래 [Dragoon](reference.md#dat-images-122) 이미지와 높이 `4`, 회전 속도([Flingy.dat - Turn Radius](reference.md#eud-6c9e20)) `40`을 연결하면 본체가 움직일 때 엔진이 보조 유닛의 보행 동작을 그대로 맞춰 준다.
- 본체 이미지 `260`과 프로브 그림자 `138`은 [Images.dat - Draw If Cloaked](reference.md#eud-667718)를 `0`으로 꺼서 영구 은폐 상태에서 화면에서 숨긴다. 반면 드라군 몸체 `122`와 광물([Mineral Chunk Type1](reference.md#dat-images-397)·`398`)·가스([Protoss Gas Orb Type1](reference.md#dat-images-399)·`400`) 이미지에는 [Images.dat - Drawing Function](reference.md#eud-669e28) `1`을 적용해 불투명하게 그린다.
- [Protoss Assimilator](reference.md#dat-units-157) 출입([Enter/Exit Gas Mine](reference.md#dat-orders-83))에는 유효한 [Sub Unit](reference.md#cunit-70)을 본체와 함께 숨겼다가 되돌리는 분기가 있어, 가스를 캘 때 드라군 몸체도 건물 안으로 자연스럽게 들어갔다 나온다. 광물 채광([Harvesting Minerals](reference.md#dat-orders-87))과 반납([Return Minerals](reference.md#dat-orders-90)) 중 운반량([Worker - Resource Carry Count](reference.md#cunit-cf))은 원판 일꾼 그대로 처리된다.

### ③ 보조 유닛으로 옮긴 광자탄 전투
본체의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)을 `130`(무기 없음)으로 비우고 [Units.dat - Attack Unit Order](reference.md#eud-663320)를 [Stay In Range](reference.md#dat-orders-21)로 바꾼 뒤, 광자탄 무기(`66`)와 탐색 사거리([Units.dat - Seek Range](reference.md#eud-662db8) `6`)를 보조 유닛(`4`)에 단다. 생성 직후 `armSubunitCombat()`으로 보조 유닛의 [Status Flags](reference.md#cunit-dc) 은폐 비트(`0x300`)만 지워 두면, 드라군이 채집 중에도 보조 유닛이 [Attack (Subunit)](reference.md#dat-orders-22)으로 적 마린을 겨냥해 사격한다.

## 주의 사항
- **여러 전역 표를 바꾸므로 프로브·골리앗 포탑·사이언스 베슬과 겹치지 않게 쓴다.** 프로브 flingy `42`, 보조 유닛 `4`, 이미지 `260`의 설정을 빌려 쓰므로 같은 맵에서 해당 원판 유닛을 함께 쓸 때는 쓰지 않는 슬롯으로 바꿔 배치한다. `restoreStockTables()`로 전체 표를 원복할 수 있다.
- **드라군 생성 직후마다 보조 유닛의 은폐 비트를 지워야 한다.** 본체에 영구 은폐(`0x00400000`)가 걸려 있어 생성 시 보조 유닛에도 은폐 비트가 따라붙으므로, `armSubunitCombat()`으로 보조 유닛의 `0x300` 비트를 해제해야 정상 탐색·교전이 이어진다.
- **건물 건설 메뉴는 열지 않는다.** 프로브 버튼 배열의 앞 5칸만 연결했으므로 드라군으로 채광과 반납·전투만 수행하며 프로토스 건물 건설 메뉴는 뜨지 않는다.
- **멀티플레이에서는 게임 시작 전 표 설정과 보조 유닛 은폐 해제를 전원이 동기 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 입력은 [Virtual Key Array](reference.md#eud-596a18)를 읽어 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
