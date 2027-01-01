# 유닛 한 기로 만드는 아홉 척 전함 함대

## 영상 설명
어두운 우주 공간에서 유닛 한 기가 아홉 척짜리 함대로 변신하고, 이어 두 종족 함대가 서로 스쳐 지나간다. 하단 HUD는 유닛 수, 시전 계획 기준 부착 이미지 수(`Images on it`), 현재 적용 중인 팔레트 색 번호를 표시한다.

- **`[J]` One unit**: 평범한 배틀크루저 한 기가 9척 전함 함대(시전 계획 기준 145장)로 바뀌어 회전하고, 활성 목록에서 떨어진 채 `MoveUnit`으로 매끄럽게 8자 곡선을 그리며 무지개 12색을 순환한다.
- **`[K]` Two units**: 미리 화면 밖에서 조립해 둔 프로토스 함대(스카웃 본체, 계획 158장)와 저그 함대(뮤탈리스크 본체, 계획 134장)가 서로 다른 색 번호를 달고 양쪽에서 부드럽게 교차 비행한다.
- **`[L]` Remove + rebuild**: 현재 함대를 `RemoveUnit` 한 줄로 지운 뒤, 다음 종족 함대를 화면 중앙에서 다시 조립한다.

## 개념
```
 ① 이미지 풀 확장 ── 빈 이미지 목록을 맵 안 600노드 배열로 교체
     │
 ② 색 도장 각인   ── 소유자 번호 18·19·24·25 맵 스프라이트를 빈 목록에서 빼 보관
     │               사라지는 본체(250)가 비운 자리에 도장을 끼우고 오더 42로 재탄생
     ▼
 ③ 12회 이미지 나무 ── 은폐 숨김 규칙으로 연결 그림을 감추고, 자기 발밑 시전(오더 119) 12회로 9척·9받침 부착
     │
 ④ 한 줄 제어     ── 색표 1바이트로 보이는 팀색 일괄 변색 · MoveUnit 일괄 이동 · RemoveUnit 일괄 제거
```

### ① 이미지 빈 목록 확장과 색 도장 각인 — 유닛 한 기에 전용 색 번호를 새긴다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md) · [이미지와 iscript](concepts/iscript.md)

함대 셋을 동시에 띄우려면 수백 장의 이미지 칸이 필요하다. 시작할 때 64바이트짜리 노드 `600`개를 이중 연결 목록으로 엮어 [First Image Pointer](reference.md#eud-57eb68)와 [Last Image Pointer](reference.md#eud-57eb70)에 넣으면, 맵이 600개 노드로 이미지 빈 목록 교체를 요청해 여유 공간을 확보한다.
- 맵에 미리 배치한 스프라이트 `367` 네 개는 스프라이트 [Player ID](reference.md#csprite-0a)가 플레이어 범위 밖인 `18, 19, 24, 25`다. 이 스프라이트들이 재생을 마쳐 빈 목록에 들어간 직후, 앞뒤 연결을 끊어 보관해 두면 영구 색 도장이 된다.
- 호스트(배틀크루저 `12`·스카웃 `70`·뮤탈리스크 `43`)는 `wait 2` 뒤 끝나는 스크립트 `250`으로 태어난다. [Sprite](reference.md#cunit-0c)가 `0`이 된 프레임에 도장을 끼우고, [Units.dat - Construction Animation](reference.md#eud-6610b0) `0`, [Build Queue 1](reference.md#cunit-98) 자기 종류, [Build Queue Slot](reference.md#cunit-a4) `0`으로 맞춘 뒤 오더 42([Unit Morph](reference.md#dat-orders-42), [Main Order State](reference.md#cunit-4e) `2`, [Order Signal](reference.md#cunit-4f) `4`)를 건다.
- 새 스프라이트는 도장의 소유자 번호(`18..25`)를 그대로 물려받으며, 이중 집계된 [Completed Unit Counts Table](reference.md#game-5cf4)은 `1`을 빼 맞춘다.

```eps
function wearStamp(f) {
    var u = host[f];
    hideAll();
    script(HOST_BODY[f], BODY);                    // 본체 스크립트 156 (애니메이션 21 -> imgol 139)
    bwrite(IMG_FULL + HOST_BODY[f], 1);
    keepBirth = dwread(BIRTH_IMG + HOST_TYPE[f] * 4);
    dwwrite(BIRTH_IMG + HOST_TYPE[f] * 4, 0);      // 건설 애니메이션 생략
    dwwrite(u + 0x0C, stampPtr[f]);                // 색 도장(소유자 18..25) 장착
    wwrite(u + 0x98, HOST_TYPE[f]); bwrite(u + 0xA4, 0);
    bwrite(u + 0x4E, 2); bwrite(u + 0x4F, bread(u + 0x4F) | 4);
    bwrite(u + 0x4D, 42);                          // 오더 42: 자기 종류로 재탄생
}
```

### ② 12회 시전 이미지 나무 — 숨은 연결 그림으로 아홉 자리를 펼친다
재탄생 직후 호스트의 [Status Flags](reference.md#cunit-dc)에 은폐 비트(`0x100`)를 켜되 본체 그리기 방식은 `0`으로 둔다. 이 상태에서 [Images.dat - Draw If Cloaked](reference.md#eud-667718)가 `0`인 이미지가 붙으면 SD와 HD 공통의 이미지 숨김 플래그(`0x40`)가 켜져 화면에 그려지지 않고, `1`인 목표 이미지만 원래 불투명 색 그대로 나타난다.
- 본체 스크립트 `156`의 애니메이션 `21`은 이미지 `139`를 제자리에 붙인다. 오더 119([Use Ability (Dark Swarm)](reference.md#dat-orders-119))의 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)을 `0`, [Orders.dat - Animation](reference.md#eud-664d40)을 `21`, [Orders.dat - Energy Technology](reference.md#eud-664e00)을 `44`로 바꾸고 자기 발밑에 `12`번 시전한다.
- 매 시전 직전 `139`번과 뒤따르는 이미지들의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 원판 스크립트로 갈아 끼운다. 스크립트 `333`이 좌우·상하 모서리(`(-126,-77)`, `(126,77)`, `(-126,77)`)로 세 갈래를 뻗고, `151`이 아래로 `42`픽셀, `84`가 `7`픽셀, `337`이 `0`픽셀씩 다음 번호를 이어 붙인다. 상대 오프셋은 부호 있는 8비트라 `256`에서 되감겨 본체 위쪽 자리까지 도달한다.
- 첫 함대는 배틀크루저 `218`·`939` 아홉 척, 받침 `356`·`357`, 숨은 연결 그림을 합쳐 시전 계획 기준 `145`장이다. 프로토스는 `158`장, 저그는 `134`장(합계 `437`장)이며 조립 후 빌린 표를 모두 원복한다.

```eps
function attach(f) {
    var u = host[f];
    plan(f, done[f]);                              // 이번 단계 갈래 경로와 목표 이미지 설정
    var here = dwread(u + 0x28);                   // X·Y 합쳐 4바이트로 이동·목표 좌표 일치
    dwwrite(u + 0x10, here); dwwrite(u + 0x18, here);
    dwwrite(u + 0x1C, here); dwwrite(u + 0x58, here);
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);      // 직전 시전의 중단 불가 비트 해제
    dwwrite(u + 0x5C, 0); bwrite(u + 0x4E, 0);
    bwrite(u + 0x54, 0); bwrite(u + 0x57, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, CAST);                        // 오더 119: 애니메이션 21 실행
}
```

### ③ 팀색 일괄 변색과 한 줄 이동·제거
- **팀색 동시 변색**: 보이는 목표 이미지는 모두 부모 스프라이트의 [Player ID](reference.md#csprite-0a)를 참조하므로, [Unit Color Table](reference.md#game-2c86)의 `8 * 소유자` 1바이트만 바꾸면 보이는 팀색 부분이 함께 변한다(중간 연결 그림은 숨겨지고 비팀색 픽셀은 유지).
- **일괄 이동과 제거**: `MoveUnit`이 본체와 스프라이트를 함께 옮기며, 1막에서는 [Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04)을 끊어 활성 목록에서 뗀 채 부드럽게 이동한다. `RemoveUnit`은 스프라이트 회수 고리로 모든 이미지를 한 번에 정리한다.

## 주의 사항
- **호스트 종류당 한 기 조건으로 제거한다.** `RemoveUnit(HOST_TYPE[f], P1)`은 해당 플레이어의 같은 종류 유닛을 모두 지우므로, 여러 함대를 함께 운용할 때는 함대마다 서로 다른 호스트 유닛 종류(`12`·`70`·`43`)를 배정하거나 위치 한정 `RemoveUnitAt`을 쓴다.
- **도장 봉인은 유닛 생성 전에 끝낸다.** 색 도장 스프라이트 네 개를 빈 목록에서 빼내기 전에 다른 유닛이나 효과를 만들면 도장 칸이 재할당되어 색 번호를 잃는다.
- **시전 중에는 `MoveUnit`을 부르지 않는다.** `MoveUnit`은 진행 중인 주 오더를 비우므로, 오더 `119` 시전 틱이 끝나 [Main Order ID](reference.md#cunit-4d)가 [Guard (Normal)](reference.md#dat-orders-2)로 돌아온 뒤에 이동한다.
- **이미지 표와 빈 목록 변경은 동기 구간에서 실행한다.** 시연의 `[J]`/`[K]`/`[L]` 키는 혼자 체험하는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. 멀티플레이에서는 모든 플레이어가 같은 프레임에 조립·이동·제거를 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
