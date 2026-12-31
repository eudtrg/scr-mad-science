# 우클릭 고리와 랠리를 폭발로 바꾸는 커서 마커

> 빈 땅 우클릭 확인 고리와 지상 랠리 표시는 같은 전용 커서 마커 스프라이트를 돌려쓴다. 이 이미지의 스크립트 번호를 야마토 불꽃이나 파란 광구로 바꾸고 1틱 재구축하면, 우클릭·예약 클릭·배럭 선택 때마다 폭발 효과가 솟는다.

![시연 영상](result/video.mp4)

## 영상 설명
무대 왼쪽에 아군 벌처, 위쪽에 미리 지상 랠리가 지정된 배럭이 놓여 있다. 하단 HUD는 현재 커서 마커 모드(원판 초록 고리·야마토 불꽃·파란 광구)를 보여 준다.

- **원판 대조**: 벌처를 고르고 빈 땅을 우클릭하면 원판의 작은 초록 고리가 5프레임 깜빡이고 사라진다.
- `[J]` **야마토 불꽃(247)**: 커서 마커 이미지를 야마토 불꽃 스크립트로 재구축한다. 벌처로 빈 땅을 우클릭하거나 Shift로 이동 경로를 네 번 연속 예약할 때마다 클릭 지점에 거대한 야마토 화염 기둥이 솟구친다.
- `[K]` **파란 광구(232)**: 커서 마커 이미지를 푸른 플라스마 구슬 스크립트로 바꾼다. 빈 땅을 우클릭하거나 지상 랠리가 지정된 배럭을 클릭해 선택하는 순간 랠리 지점에 푸른 광구가 터진다.
- `[L]` **원판 초기화(288)**: 커서 마커를 원판 초록 고리 스크립트로 다시 재구축하고 벌처를 처음 자리로 되돌린다.

## 개념
```
 ① 빈 땅 우클릭 확인 / 지상 랠리 표시 ── 전용 커서 마커(스프라이트 318 · 이미지 445) 공유
        │
 ② Images.dat - Iscript ID[445] (0x66F33C) 4바이트 수정
    원판 288 ─▶ 247(야마토 불꽃) 또는 232(파란 광구)
        │ (이미 생성된 스프라이트 슬롯 0은 옛 스크립트 헤더를 캐시하고 있음)
        ▼
 ③ 화면 밖 보조 유닛 1틱 재구축
    보조 오버로드의 Sprite 포인터 ─▶ 슬롯 0(0x629D98) 잠시 연결
    Order Signal |= 4 + Zerg Birth(Order 41) 1틱 실행 ─▶ 이미지 445 새로 생성
    다음 틱에 보조 오버로드 원래 Sprite 복원 ─▶ 클릭·랠리마다 새 폭발 애니메이션 재생
```

### ① 커서 마커 공유와 4바이트 스크립트 교체
→ 개념 카드: [이미지와 iscript](../../concepts/iscript.md)

빈 땅에 이동 명령을 내릴 때 뜨는 확인 고리와 지상 랠리가 잡힌 건물을 고를 때 뜨는 랠리 표시는 [Cursor Marker](ref:dat-sprites-318)(이미지 [Cursor Marker](ref:dat-images-445)) 전용 스프라이트 객체를 함께 쓴다. 원판 이미지 445는 `blackx.grp`에 스크립트 `288`이 묶여 5프레임만 반짝이고 사라진다.
- [Images.dat - Iscript ID](ref:eud-66ec48)의 445번 칸(`0x66F33C`, 4바이트)에 유효 범위(`0..410`) 안의 다른 스크립트 번호(`247` 야마토 불꽃, `232` 파란 플라스마 광구)를 써 넣는다.
- 하지만 커서 마커 스프라이트는 게임 시작 시 이미 슬롯 `0`(`0x629D98`)에 생성되어 이전 스크립트 헤더를 캐시하고 있으므로, DAT 4바이트만 고쳐서는 화면의 고리가 바뀌지 않는다.

### ② 보조 유닛 1틱 재구축 — 스프라이트 슬롯 0의 이미지를 새로 만든다
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

먼저 슬롯 `0`의 [Sprite ID](ref:csprite-08)가 `318`인지 확인한 뒤, 화면 밖에 세워 둔 무적 보조 유닛(P6 오버로드)의 [Sprite](ref:cunit-0c) 포인터를 1틱 동안만 슬롯 `0`으로 바꿔 끼운다.
- 보조 유닛의 [Order Signal](ref:cunit-4f)에 비트 `4`를 세우고 [Main Order State](ref:cunit-4e)를 `0`, [Main Order ID](ref:cunit-4d)를 [Zerg Birth](ref:dat-orders-41)로 주면 엔진이 슬롯 `0`의 이미지 `445`를 방금 고친 DAT 스크립트 번호로 다시 구축한다.
- 바로 다음 틱에 `finishClickRingRebuild()`가 보조 유닛의 원래 [Sprite](ref:cunit-0c) 포인터를 되돌리고 [Hold Position (Normal)](ref:dat-orders-107)로 복귀시켜 스프라이트 중복 갱신과 누수를 막는다.
- 이후 빈 땅 우클릭이나 [Rally - Rally Coordinates](ref:cunit-f8)가 설정된 배럭 선택 시 엔진이 슬롯 `0`을 그 좌표로 옮겨 깨우면서 새 폭발 스크립트가 그대로 재생된다.

```eps
const IMG_ISCRIPT_CURSOR = 0x66F33C; // Images.dat - Iscript ID[445]
const CURSOR_SPRITE      = 0x629D98; // 커서 마커 스프라이트 슬롯 0
const ORD_ZERG_BIRTH     = 41;

function setClickRingScript(helperUnit, helperUid, helperOwner, parkLoc, scriptId) {
    if (scriptId >= 411 || wread(CURSOR_SPRITE + 0x08) != 318) return 0;
    dwwrite(IMG_ISCRIPT_CURSOR, scriptId);          // 4B 스크립트 교체
    savedSprite   = dwread(helperUnit + 0x0C);
    pendingHelper = helperUnit;
    dwwrite(helperUnit + 0x0C, CURSOR_SPRITE);      // 슬롯 0 임시 연결
    MoveUnit(1, helperUid, helperOwner, $L("Anywhere"), parkLoc);
    bwrite(helperUnit + 0x4E, 0);
    bwrite(helperUnit + 0x4F, bread(helperUnit + 0x4F) | 4);
    bwrite(helperUnit + 0x4D, ORD_ZERG_BIRTH);      // 1틱 이미지 재구축
    return 1;
}
```

## 주의 사항
- **빈 땅 클릭과 위치가 설정된 지상 랠리에서 동작한다.** 유닛을 직접 우클릭하면 별도의 유닛 표적 표시 경로로 갈 수 있으며, 건물의 랠리 좌표가 `0`이거나 건물 자신의 좌표와 같으면 랠리 마커를 띄우지 않는다.
- **DAT 4바이트만 바꿔서는 적용되지 않는다.** 스크립트 번호 변경 뒤 보조 유닛의 포인터 교체와 1틱 재구축, 다음 틱 원복까지 함께 실행해야 한다.
- **유효 스크립트 상한과 슬롯 0을 확인한다.** 스크립트 번호는 `0..410` 범위만 쓰고, 재구축 전 슬롯 `0`의 [Sprite ID](ref:csprite-08)가 `318`인지 반드시 검사한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 재구축한다.** 시연의 `[J]`·`[K]`·`[L]` 키는 [Virtual Key Array](ref:eud-596a18)에서 로컬 키를 읽어 빈 [Player Alliances](ref:game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
