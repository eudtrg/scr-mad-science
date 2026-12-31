# 날아서 가스 배달하는 공중 리파이너리

> 리파이너리에 비행 건물 속성·이륙 명령 카드·스타포트 스크립트를 연결하고 가이저에도 비행 속성을 켠다. 리파이너리가 협곡을 건너 본진 앞 공중에서 가스를 공급하고, 격추되면 공중 중립 베스핀 가이저로 바뀐다.

![시연 영상](result/video.mp4)

## 영상 설명
우주 플랫폼 무대가 건널 수 없는 협곡을 사이에 두고 좌우 두 섬으로 나뉜다. 왼쪽 섬에는 가스 5,000을 담은 파란 리파이너리 1채(체력 270), 오른쪽 섬에는 커맨드 센터 1채, SCV 4기, 마린 6기(공격력 7단계)가 대기한다. 하단 HUD는 리파이너리 상태(`LANDED` / `AIRBORNE` / `AIRBORNE GEYSER!`), 동쪽 이동량(`Travel`), 채취한 가스량과 모드 키(`[J]`·`[K]`·`[L]`)를 표시한다.

- `[J]` **비행 리파이너리 켜기 (기본)**: 리파이너리를 선택해 이륙 버튼을 누르면 공중으로 떠올라 협곡을 건너 오른쪽 커맨드 센터 옆 공중(`+248`픽셀 동쪽)에 자리를 잡는다. 왼쪽 섬 원래 자리는 깨끗이 비워진다.
- **공중 가스 채취**: 오른쪽 섬의 지상 SCV 4기를 떠 있는 리파이너리에 우클릭하면 건물 아래로 들어가 초록 베스핀 가스를 캐서 커맨드 센터에 반납하며 플레이어 가스가 올라간다.
- **격추 → 공중 베스핀 가이저**: 아군 마린 6기로 공중 리파이너리를 강제 공격해 터뜨리면, 파괴 변환과 함께 그 자리 공중에 중립 베스핀 가이저가 남는다.
- `[K]` **원판 대조 / `[L]` 초기화**: `[K]`는 원판 고정 리파이너리로 전환해 이륙 불가 상태를 보여 주고, `[L]`은 무대를 처음 상태로 되돌린다.

## 개념
```
 리파이너리(110) + 베스핀 가이저(188) 1회 초기 패치
        │
 ① 리파이너리 비행 해금
   • Advanced Flags (110): 비행 건물 비트(0x20) 추가 · 우클릭 이동(2)
   • Flingy.dat (105): 이동 제어 1 (원판 flingy 105에 속도·가속·선회 값 이미 존재)
   • Images.dat (307): 스타포트 iscript(134) 연결 · s_button[110]: 이착륙 5버튼 카드
        │
        ▼ 협곡 횡단 비행 → 본진 앞 공중 정지
 ② 공중 가스 채취 ── 완성된 자기 가스 건물은 공중 상태에서도 SCV 채취 판정 통과
        │
        ▼ 마린 격추 → 원판 사망 변환(110 → 188)
 ③ 공중 가이저화 ── 가이저(188)의 Advanced Flags에서 건물 비트(0x01) 해제 + 비행체 비트(0x04) 추가
```

### ① 리파이너리에 비행 능력과 이착륙 명령 카드 열기
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md) · [flingy](../../concepts/flingy.md) · [이미지와 iscript](../../concepts/iscript.md) · [명령 카드](../../concepts/button-set.md)

[Terran Refinery](ref:dat-units-110)는 원래 고정 건물이지만, 리파이너리가 쓰는 원판 비행 항목 `105`에는 이미 커맨드 센터급 속도(`427`), 가속도(`33`), 정지 거리(`2763`), 선회력(`27`)이 들어 있다. 리파이너리 생성 전에 다음 다섯 항목을 한 번만 열어 두면 직접 이륙해 날아다닌다.
- [Units.dat - Advanced Flags](ref:eud-664080)의 리파이너리 칸(`110`)에 비행 건물 비트(`0x20`)를 켜고, [Units.dat - Right-click Action](ref:eud-662098)을 이동(`2`)으로, [Flingy.dat - Movement Control](ref:eud-6c9858)의 항목 `105`를 `1`로 바꾼다.
- [Refinery](ref:dat-images-307)의 [Images.dat - Iscript ID](ref:eud-66ec48)를 원판 스타포트 스크립트(`134`)로 연결해 이륙·착륙·사망 동작이 5프레임 GRP(`0..4`) 위에서 정상 동작하도록 맞추고, [s_button Offset](ref:eud-5187e8)의 리파이너리 항목에 이동·정지·순찰·착륙·이륙 5버튼 카드를 연결한 뒤 [Current Button Set](ref:eud-68c14c)을 갱신한다.

```eps
function enableFlyingRefinery() {
    saveDefaults();
    dwwrite(UNITS_FLAGS + UID_REFINERY * 4, bakFlags | FLAG_FLYING_BLD);              // 리파이너리 비행(0x20)
    dwwrite(UNITS_FLAGS + UID_GEYSER * 4, (bakGeyserFlags | FLAG_FLYER) & ~FLAG_BUILDING); // 가이저 공중화
    bwrite(UNITS_RCLICK + UID_REFINERY, 2);                                           // 우클릭 이동
    bwrite(FLINGY_CTRL + FLINGY_REFINERY, 1);                                         // 이동 제어 1
    dwwrite(IMAGES_ISCRIPT + IMG_REFINERY * 4, ISCRIPT_STARPORT);                     // 스타포트 iscript 134
    // 빈 영웅 버퍼(BTN_BUF)에 이착륙 5버튼 기록 후 s_button[110] 연결
    dwwrite(S_BUTTON_REF + 0, 5);
    dwwrite(S_BUTTON_REF + 4, BTN_BUF);
    dwwrite(S_BUTTON_REF + 8, 0xFFFF);
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);
}
```

### ② 공중 가스 채취와 격추 뒤 공중 가이저 변환
완성된 자기 소속 리파이너리는 [Status Flags](ref:cunit-dc)의 공중 비트(`0x04`)가 켜진 상태에서도 SCV의 가스 채취 판정([Enter/Exit Gas Mine](ref:dat-orders-83))을 통과한다. 덕분에 오른쪽 섬으로 배달해 공중에 띄워 두기만 하면 SCV가 [Resource - Resource Count](ref:cunit-d0)에서 가스를 캐서 [Player Gas](ref:game-30)로 반납한다.
- 공중 리파이너리를 격추하면 원판 사망 처리가 [Unit Type](ref:cunit-64)을 [Vespene Geyser](ref:dat-units-188), [Player ID](ref:cunit-4c)를 중립(`11`)으로 바꾼다. 이때 엔진이 새 유닛 종류의 특성 표에서 공중 비트(`0x04`)와 건물 비트(`0x01`)를 다시 읽어 반영하고 그림 높이([Elevation Level](ref:csprite-0d))도 초기화한다.
- 따라서 리파이너리만 비행 가능으로 바꿔서는 공중 가이저가 유지되지 않는다. `enableFlyingRefinery()`에서 가이저(`188`)의 `Advanced Flags` 건물 비트(`0x01`)를 끄고 비행체 비트(`0x04`)를 함께 켜 두어야 격추 뒤 공중 상태의 중립 가이저가 성립한다.

## 주의 사항
- **리파이너리 생성 전에 설정을 마쳐야 한다.** `CreateUnit` 시점에 [Images.dat - Iscript ID](ref:eud-66ec48)와 비행 속성을 읽으므로 생성 전에 `enableFlyingRefinery()`를 호출한다. `disableFlyingRefinery()`로 모든 변경 값을 원판으로 되돌릴 수 있다.
- **베스핀 가이저(`188`)의 속성 변경이 전역으로 걸린다.** 가이저의 건물 비트를 끄고 비행체 비트를 켜기 때문에 맵의 모든 [Vespene Geyser](ref:dat-units-188)가 공중 속성을 공유한다. 일반 지상 가이저를 함께 쓰는 맵이라면 격추 변환 순간에만 잠시 바꾸고 원복하는 방식으로 분리한다.
- **HUD의 `Travel`은 누적 비행 거리가 아니라 출발 X에서의 동쪽 증가량이다.** 리파이너리가 오른쪽 섬에 닿은 뒤 제자리에서 맴돌거나 왼쪽으로 되돌아가면 `refDx`는 시작점 X 대비 현재 동쪽 거리만 보여 준다.
- **멀티플레이에서는 설정과 복원을 전원이 같은 프레임에 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 [Virtual Key Array](ref:eud-596a18) 입력을 동맹 패킷으로 동기 전달한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
