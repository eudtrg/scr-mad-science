# 마린 몸집으로 그리는 지형 등고선

## 영상 설명
우주 플랫폼에 왼쪽 반도, 32픽셀 폭의 좁은 다리, 오른쪽 넓은 섬이 이어져 있고 맵 전체에 마린은 `0`기다. 화면 밖에서 수평 7줄 스캔 빔이 세 번 지나가며 3색 등고선을 찍어 낸다. 하단 HUD는 마린 수(`0`), 현재 회차와 반폭 설정, 살아 있는 도장 수를 표시한다.

- `[J]` **3단계 자동 스캔 (기본)**: 1차 초록(반폭 `1px`, 상자 폭 `3px`)이 반도·좁은 다리·오른쪽 섬 전체에 `95`점을 찍고, 2차 하늘(반폭 `20px`, 상자 폭 `41px`)은 좁은 다리와 가장자리가 깎인 `48`점을, 3차 금빛(반폭 `44px`, 상자 폭 `89px`)은 오른쪽 섬 깊은 중심부만 남은 `18`점을 찍는다(합계 `161`점). 완성된 3색 등고선은 유한 잔광이 끝나며 차례로 사라져 살아 있는 도장 수 `0`의 맨땅으로 돌아온다.
- `[K]` **단일 회차 스캔**: 1차→2차→3차를 한 번 누를 때마다 한 단계씩 실행한다.
- `[L]` **수동 즉시 지우기**: 자동 소멸을 기다리지 않고 화면 밖 더미 파일런 회수 경로로 남은 도장을 최대 4개씩 순차 회수한다.

## 개념
```
 ① 수평 7줄 스캔 빔 (럴커 가시 무기 109 · 피해 0 · 스프라이트 510 → 2프레임마다 grdsprol 511)
        │
        ▼ grdsprol이 매번 마린(0번)의 Units.dat - Unit Dimensions를 읽어 지형 윤곽 검사
 ② 마린 상자 반폭(LTRB) 3단계 변경 (맵 위 마린 0기)
    1차 반폭  1px (상자  3× 3px) → 이미지 523 (초록, 유한 iscript  5: 250f) → 전체 + 다리 95점
    2차 반폭 20px (상자 41×41px) → 이미지 524 (하늘, 유한 iscript 19: 200f) → 다리 침식   48점
    3차 반폭 44px (상자 89×89px) → 이미지 531 (금빛, 유한 iscript 71: 150f) → 깊은 중심부 18점
        │
        ▼ 각 유한 스크립트의 end 명령 실행 → 이미지 해제 → 빈 효과 객체 자동 회수 (도장 0개)
```

### ① `grdsprol`과 마린(0번) 충돌 상자 — 마린 없이도 지형을 깎는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

[Subterranean Spines](reference.md#dat-weapons-109)의 비행 스프라이트(`510`, iscript `395`)는 2프레임마다 `grdsprol` 명령으로 땅 위에만 찍히는 도장 스프라이트(`511`)를 생성한다.
- `grdsprol`은 찍을 좌표가 지상 지형 안에 맞는지 검사할 때 **항상 유닛 번호 `0`(마린)의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)**을 지형 윤곽 검사 함수에 넘긴다.
- 맵에 마린이 한 기 없어도 마린의 상하좌우 반폭(LTRB)을 `1px`·`20px`·`44px`(실제 상자 폭 `3px`·`41px`·`89px`)로 바꾸며 스캔하면, 상자가 지형 경계나 우주 빈 공간에 걸리는 좁은 다리와 모서리부터 차례로 도장이 걸러져 3겹 등고선이 만들어진다.

```eps
// 각 회차마다 마린(0번)의 상하좌우 반폭과 도장 이미지(511)를 바꾼다 (tech.eps)
function configurePass(boxHalf, stampImgId) {
    wwrite(UNITS_BOX_BASE + 0, boxHalf);          // 0x6617C8 (Left)
    wwrite(UNITS_BOX_BASE + 2, boxHalf);          // Top
    wwrite(UNITS_BOX_BASE + 4, boxHalf);          // Right
    wwrite(UNITS_BOX_BASE + 6, boxHalf);          // Bottom
    wwrite(SPRITES_IMAGE + SPRITE_STAMP * 2, stampImgId); // 0x666160 + 511*2
}
```

### ② 스캔 탄환과 유한 잔광 — `end` 명령으로 빈 효과까지 스스로 정리된다
지형을 깎는 기준은 마린 상자지만, 빔 발사와 3색 잔광·자동 소멸을 위해 관련 데이터 표를 함께 설정한다.
- [Subterranean Spines](reference.md#dat-weapons-109)의 [Weapons.dat - Effect](reference.md#eud-6566f8)를 `0`으로 두어 피해와 어그로를 끄고, [Weapons.dat - Maximum Range](reference.md#eud-657470)와 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)(`12px/f`)로 24px 간격의 균일한 스캔 격자를 만든다.
- 도장 스프라이트(`511`)의 [Sprites.dat - Image](reference.md#eud-666160)를 회차별로 `523`(5프레임)·`524`(11프레임)·`531`(10프레임)으로 바꾸고, 각 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)과 [Images.dat - Iscript ID](reference.md#eud-66ec48)에 유한 원판 스크립트 `5`(`250`프레임), `19`(`200`프레임), `71`(`150`프레임)을 배치한다.
- 유한 스크립트가 `end`로 이미지를 해제하면 엔진이 이미지가 빈 효과 오브젝트까지 자동으로 회수해, 살아 있는 도장 수가 `0`으로 깨끗하게 내려온다.

### ③ 수동 삭제 `[L]` — 파일런 오라 칸을 빌린 배치 회수 경로
기본 자동 소멸과 별개로, `[L]` 키를 누르면 타일 줄에서 살아 있는 `511` 스프라이트를 찾아 화면 밖 더미 파일런(`156`)의 오라 스프라이트 칸에 꽂고 같은 틱에 `RemoveUnitAt`으로 제거해 회수를 예약한다.
- 한 번의 처리에서 최대 4개씩 예약하고 다음 틱의 정리가 끝나기를 기다린 뒤 반복해 남은 도장을 순차 회수한다.

```eps
// 수동 [L] 전용: 더미 파일런의 오라 슬롯(+0xD0)에 도장 스프라이트를 연결해 회수 예약 (tech.eps)
CreateUnit(1, UNIT_PYLON, tmpLoc, owner);
if (dwread(NEXT_UNIT) == pyPtr || wread(pyPtr + 0x64) != UNIT_PYLON) return 0;
if (dwread(pyPtr + 0x0C) == 0 || dwread(pyPtr + 0xD0) != 0) return 0;
dwwrite(pyPtr + 0xD0, stampSp);
setloc(tmpLoc, rx1, ry1, rx2, ry2);
RemoveUnitAt(1, UNIT_PYLON, tmpLoc, owner);
```

## 주의 사항
- **마린 충돌 상자와 무기·이미지 표는 전역 표다.** 맵에 실제 마린이 활동 중이라면 스캔 동안 충돌 크기가 같이 바뀌므로, 스캔이 끝나면 `restoreLidarTech()`로 원복한다.
- **회차별 `1px`·`20px`·`44px`는 각 방향 반폭이다.** 실제 충돌 상자 폭은 `3px`·`41px`·`89px`이므로 원하는 통로 차감 폭에 맞춰 반폭을 계산한다.
- **수동 `[L]` 회수는 한 번에 최대 4개씩 틱을 나누어 실행한다.** 회수를 예약한 스프라이트를 다음 틱 정리 전에 중복 지정하지 않도록 배치 사이에 1~2틱 대기한다.
- **표 설정과 키 입력은 모두 동기 구간에서 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 키는 [Player Alliances](reference.md#game-e544)의 미사용 비트를 실어 보내는 명령 패킷으로 모든 클라이언트에 동기 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
