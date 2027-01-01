# 배틀크루저 갑판을 밟고 건너는 마린 부대

## 영상 설명
위와 아래에 똑같은 해협 두 개가 나란히 놓인다. 양쪽 모두 왼쪽 섬에 마린 24기, 바다 위에 무장을 비운 배틀크루저 5척, 오른쪽 섬에 히드라리스크 5기와 벙커 1채가 배치된다. 하단 HUD는 위·아래 상륙 인원과 현재 진행 단계를 보여 준다.

- **위쪽 대조 레인**: 전함 5척이 바다 위에 줄지어 떠 있지만 관문을 열지 않는다. 공격 명령을 내려도 마린 부대는 서쪽 해안에 막혀 0기만 건넌다.
- **아래쪽 갑판 다리**: 전함 5척이 2층으로 내려와 해협을 잇는다. 24기로 출발한 마린 부대가 갑판 위를 뛰어 건너며 교전하고, 한때 최대 20기가 동시에 갑판 위에 올라선다.
- **다리 단절과 복구**: 적 스커지 5기가 가운데 전함을 격추하면 그 칸 관문이 즉시 닫혀 위에 서 있던 병력이 함께 떨어지고 열린 칸이 5개에서 4개로 준다. 잠시 뒤 남쪽에서 예비 전함이 빈자리에 들어와 자리 잡으면 다리가 다시 열려 생존 병력이 상륙해 적 섬을 점령한다.
- `[L]` **초기화**: 두 레인의 유닛을 치우고 5척 정렬부터 다시 시작한다.

## 개념
```
 맵 왼쪽 절반 (실제 판정: 평지)  ◄── 화면 타일 X +64 이동 ──  맵 오른쪽 절반 (바다 그림)
        │
        ▼ 해협을 막는 투명 무적 중립 파일런 54개 (각 64×64)
 ① 관문 개폐  ── 관문 중심 ±28px 안에 등록 전함이 있으면 색 슬롯 9(적대=통과), 없으면 8(동맹=차단)
        │
        ▼ 전함 그리기 층 하강 (오더 169) + 몸체 충돌 무시 비트 재설정
 ② 갑판 연출  ── 전함은 2층(마린 4층 아래)으로 그려지고 지상 유닛이 선체에 걸리지 않음
        │
        ▼ 전함 격추 시 관문 폐쇄
 ③ 단절·복구  ── 닫힌 칸 위 지상군 제거 · 예비 전함이 중심에 들어오면 관문 재개방
```

### ① 평지 위 바다 그림과 숨은 중립 관문
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

이 맵은 지형 판정을 바다와 땅 사이로 바꾸지 않는다. 128×64 맵의 왼쪽 절반은 처음부터 걸을 수 있는 평지이고, 오른쪽 절반에 같은 위치의 바다 지형을 그려 둔다. 매 프레임 [glScrollPixelX](reference.md#eud-62848c)·[glScrollPixelY](reference.md#eud-6284a8)에서 현재 화면 타일 좌표를 구해 X에 `64`를 더한 뒤 [Screen Tile Position](reference.md#game-e0)에 쓰면, 판정은 왼쪽 평지에서 돌면서 화면에는 오른쪽 바다가 그려진다.
- 바다 구간은 투명한 무적 중립 [Protoss Pylon](reference.md#dat-units-156) 54개로 막는다. [Units.dat - Unit Dimensions](reference.md#eud-6617c8)를 `32×32×31×31`로 맞춰 한 채가 정확히 64×64 픽셀 칸을 빈틈없이 덮게 하고, [Images.dat - Draw If Cloaked](reference.md#eud-667718)를 `0`으로 끈 뒤 보조 오더 [Cloak](reference.md#dat-orders-109)을 걸어 화면에서 완전히 감춘다.
- 각 파일런의 [Status Flags](reference.md#cunit-dc)에 관문 비트(`0x00400000`)와 무적 비트(`0x04000000`)를 켠다. 관문 비트가 켜진 중립 건물은 스프라이트의 [Player ID](reference.md#csprite-0a)와 적대 관계인 유닛만 통과시키고 동맹은 막는다.
- [Player Alliances](reference.md#game-e544)에서 모든 플레이어가 슬롯 `8`과는 동맹(`1`), 슬롯 `9`와는 적대(`0`)가 되게 설정해 두면, 스프라이트의 `Player ID` 1바이트만 `8 ↔ 9`로 바꿔 관문을 즉시 열고 닫을 수 있다.

```eps
// 매 프레임 등록된 전함 위치로 중립 파일런 관문을 열고 닫는다
function updateWalls(loc, uidA, ownerA, uidB, ownerB) {
    for (var s = 0; s < MAX_SHIPS; s++) {
        var ship = shipU[s];
        if (isAlive(ship) == 0) { shipU[s] = 0; continue; }
        dwwrite(ship + 0xDC, dwread(ship + 0xDC) | FLAG_NO_BODY);  // 0x00200000 충돌 무시
    }
    for (var i = 0; i < wallCount; i++) {
        var open = hasShipOver(wallX[i], wallY[i]);                // 중심 ±28px 이내 전함 확인
        if (open == wallOpen[i]) continue;
        wallOpen[i] = open;
        var sprite = dwread(wallU[i] + 0x0C);
        if (open != 0) { bwrite(sprite + 0x0A, SLOT_GATE); continue; }
        bwrite(sprite + 0x0A, SLOT_WALL);
        setloc(loc, wallX[i] - 29, wallY[i] - 29, wallX[i] + 29, wallY[i] + 29);
        KillUnitAt(All, uidA, loc, ownerA);
        KillUnitAt(All, uidB, loc, ownerB);
    }
}
```

### ② 전함을 마린 아래 층으로 내리고 충돌 풀기
공중 전함이 마린을 덮지 않도록 [Units.dat - Elevation Level](reference.md#eud-663150)의 배틀크루저 칸을 잠시 `2`로 바꾸고 [Order Signal](reference.md#cunit-4f) 비트 `1`과 [Order Queue Timer](reference.md#cunit-85) `0`, 주 오더 [Close Door](reference.md#dat-orders-169)를 걸어 전함 스프라이트 높이를 2층(마린 4층 아래)으로 내린다. 대기가 끝나면 전역 높이 값은 즉시 원복한다.
- 오더 169로 그리기 층을 바꾸는 과정이 충돌 판정을 다시 켜므로, 그리기 층 변경과 별개로 `updateWalls()`에서 살아 있는 다리 전함의 [Status Flags](reference.md#cunit-dc)에 몸체 충돌 무시 비트(`0x00200000`)를 매 프레임 유지한다.
- 자리 잡은 전함에는 `0x00001000` 비트를 켜 다른 비행 유닛에 밀리지 않게 고정하고, 시연용 전함의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)과 [Units.dat - Air Weapon](reference.md#eud-6616e0)은 모두 `130`(무기 없음)으로 비워 보병 전투만 또렷하게 보여 준다.

### ③ 가운데 전함 격추와 예비함 복구
전함이 터져 관문 중심 `±28`픽셀 안에서 사라지면 해당 파일런의 색 슬롯이 `8`로 돌아가 통로가 닫힌다. 닫힌 관문 안에 갇히지 않도록 테두리 안쪽(`±29`픽셀)에 서 있던 지상군을 바로 정리한다. 이후 예비 전함이 빈칸 중심으로 들어와 정지하면 같은 검사로 슬롯이 다시 `9`로 바뀌어 다리가 이어진다.

## 주의 사항
- **중립 파일런의 충돌 크기와 은폐 표시를 전역 표에서 바꾼다.** 맵의 다른 [Protoss Pylon](reference.md#dat-units-156)에도 같은 64×64 크기와 은폐 시 미표시 규칙이 적용되므로, 관문 전용으로만 쓰거나 일반 파일런과 겹치지 않게 설계한다.
- **관문이 닫힐 때 안쪽 유닛을 치우지 않으면 갇힌다.** 중립 관문이 다시 벽(`SLOT_WALL`)으로 바뀐 순간 칸 내부에 남은 지상군은 길찾기가 막히므로, `KillUnitAt`으로 제거하거나 미리 밀어내야 한다.
- **화면 타일 이동은 로컬 화면 전용이고, 관문 개폐는 동기 처리다.** `showPicture()`의 [Screen Tile Position](reference.md#game-e0) 쓰기는 각 화면에 따로 적용되지만, [Player ID](reference.md#csprite-0a)·[Status Flags](reference.md#cunit-dc)·[Sprite](reference.md#cunit-0c)·[Main Order ID](reference.md#cunit-4d) 조작은 모든 플레이어가 같은 프레임에 실행해야 한다. `[L]` 키는 싱글 시연용 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **전함이 완전히 멈춘 뒤 다리를 열어야 깜빡임이 없다.** 이동 중 관성이 남으면 중심 ±28픽셀 경계를 스치며 관문이 닫힐 수 있으므로, `isParked()`로 목표 중심 ±8픽셀 안착을 확인한 뒤 `0x00001000` 비트로 위치를 고정한다.
