# 시체가 일어나 뒤로 걷는 전투 되감기

## 영상 설명
위아래 두 길에서 드라군 12기 대 히드라리스크 16기가 같은 배치로 교전한다. 화면 아래 글씨는 위·아래 남은 드라군 수, 되감기 복귀 수(`<< Dragoons`), 1번 부대지정(`Group 1`)과 반격 중 남은 히드라리스크 수다.

- **1차 교전**: 두 길 모두 드라군 12기가 동쪽으로 걸어 나가 사격한 뒤 전열부터 차례로 쓰러진다. 위쪽 길은 전멸한 채 그대로 남고 생존 히드라리스크가 앞으로 밀고 들어온다.
- **`[J]` 아래쪽 전투 되감기**: 아래쪽 길만 거꾸로 돌아간다. 파란 드라군 웅덩이와 붉은 히드라리스크 피웅덩이가 오므라들고, 쓰러진 순서의 반대로 몸체가 일어난다. 이어 드라군 12기는 동쪽을 본 채 원판 보행 자세와 그림자를 맞춰 84픽셀을 뒤로 걸어 출발선에 안착하고, 히드라리스크도 각자 지나온 길을 되짚어 돌아간다.
- **합류와 반격**: 되감기 막바지에 왼쪽에서 하이 템플러 4기가 걸어 들어온다. 복귀가 끝나면 처음 지정해 둔 1번 부대(`Group 1`)로 드라군 12기가 그대로 잡히고, 사이오닉 스톰 4방과 드라군 일제 사격으로 아래쪽 히드라리스크 16기를 쓰러뜨린 뒤 동쪽으로 진격한다.

## 개념
```
 전투 중 (매 틱 기록) ── 좌표 · 체력 · 실드 · 방향 · 보행 프레임을 배열에 저장
        │
        ▼ 사망 감지 (Main Order ID == 0, HP == 0)
 ① 제자리 숨김   ── 원본을 외곽 대기소 없이 사망 좌표에 1 HP로 고정 · 잠복 은폐로 은폐음 생략
        │          화면에는 같은 좌표에 1틱짜리 붕괴·웅덩이 그림만 교체 표시
        ▼ [J] 되감기 시작
 ② 시체 역조립   ── 웅덩이 → 붕괴 5단계(드라군 14틱 / 히드라 16틱)를 전사 역순으로 역재생
        │
        ▼ 원본 복귀 이동
 ③ 역보행 연출   ── 1×1 건물 크기 + 오더 155로 원본을 매 틱 정확 이동 · 본체+그림자 짝 프레임을 1틱씩 표시
        │
        ▼ 출발선 도착
 ④ 상태 복구     ── 충돌·경로·무적·잠금 정리 + 대기 오더·버튼 카드 복구 → 기존 1번 부대지정 그대로 반격
```

### ① 제자리 숨김 — 원본을 살려 둔 채 은폐음 없이 감춘다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

이미 완전히 사라진 유닛을 되살리는 것이 아니라, 아래쪽 길 유닛의 [Main Order ID](reference.md#cunit-4d)가 [Die](reference.md#dat-orders-0)로 떨어지고 [HP](reference.md#cunit-08)가 `0`이 된 틱에 즉시 가로챈다.
- 원본의 체력을 `1`(`256`)로 살리고 [Status Flags](reference.md#cunit-dc)의 무적·경로 제외·잠복 비트(`0x04200010`)와 [Movement State](reference.md#cunit-97) 정지(`6`)를 건 뒤 [Secondary Order ID](reference.md#cunit-a6)에 [Cloak](reference.md#dat-orders-109)을 넣어 그 자리에 숨긴다. 잠복 비트로 은폐 전환음을 건너뛰고 [Is Cloaked](reference.md#cunit-96)로 은폐 상태를 확인한다. 숨겨 둔 동안 매 틱 [Visibility Status](reference.md#cunit-e4)를 `0`으로 지우고 [Cloak Detection Timer](reference.md#cunit-91)를 `10`으로 다시 맞춰 탐지 판정이 갱신되지 않게 한다.
- 원본이 외곽 대기소로 이동하지 않고 사망 좌표에 그대로 있으므로 [Sprite](reference.md#cunit-0c)와 [Kill Count](reference.md#cunit-8f), 기존 부대지정이 유지된다. 복귀 후 1번 부대를 선택하면 [Player 1 Selection Group](reference.md#eud-6284e8)에서 원래 드라군 12기를 확인할 수 있다.

```eps
function hide(i) {
    const u = uP[i];
    maskwrite_epd(uE[i] + 55, 16, 16); // Status Flags: 잠복 비트(0x10)로 전환음 생략
    bwrite(u + 0xA6, 109);             // Secondary Order ID: Cloak
    dwwrite(u + 0xE4, 0);              // Visibility Status: 전 플레이어 비가시
    bwrite(u + 0x91, 10);              // Cloak Detection Timer를 10으로 설정
}
```

### ② 시체·붕괴 2단 역조립 — 정지 프레임 한 장씩 찍어 역재생한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

드라군과 히드라리스크의 시체 웅덩이·붕괴 모션은 [Sprites.dat - Image](reference.md#eud-666160), [Images.dat - Graphics Turns](reference.md#eud-66e860), [Images.dat - Use Full Iscript](reference.md#eud-66d4d8), [Images.dat - Iscript ID](reference.md#eud-66ec48)(정지 스크립트 `203`)와 [Tileset](reference.md#game-ec)에 원하는 프레임 번호를 잠깐 넣어 1틱짜리 그림을 찍어 낸 뒤 곧바로 표를 복원하는 방식으로 표시한다.
- 웅덩이는 50틱 간격으로 단계가 바뀌고, 붕괴 구간은 드라군 14틱(드러난 다리 프레임 `410..414`), 히드라리스크 16틱(`204..211`)을 앞뒤 같은 시간표로 쓴다.
- `[J]`를 누르면 전투 시계 커서를 한 틱씩 거꾸로 돌리며 웅덩이가 오므라든 뒤 전사 역순으로 붕괴 프레임이 일어난다.

### ③ 그림자 동반 역보행과 1번 부대지정 복귀
→ 개념 카드: [현재 오더](concepts/current-order.md)

시체 조립이 끝난 유닛은 기록해 둔 좌표·[HP](reference.md#cunit-08)·[Shield Points](reference.md#cunit-60)·방향([Current Direction 1](reference.md#cunit-21))을 매 틱 거꾸로 돌려받는다.
- [Units.dat - Building Dimensions](reference.md#eud-662860)을 `1×1`(`0x00010001`)로 잠깐 줄인 상태에서 [Order Target X](reference.md#cunit-58)에 이전 틱 좌표를 넣고 [Unknown CTF COP 2](reference.md#dat-orders-155)를 걸면 겹침 검사에 걸리지 않고 매 틱 정확한 [Position X](reference.md#cunit-28)로 옮겨진다.
- 이동하는 동안 원본은 숨긴 채 본체 이미지와 그림자 이미지(`img + 1`)를 짝지어 1틱씩 그려 낸다. 드라군 12기는 동쪽을 바라본 채 원판 8단계 보행 프레임(`136..255`, 17 간격)을 거꾸로 재생하며 두 보폭 `84`픽셀을 뒤로 걷고, 히드라리스크는 각자의 이동 기록을 거슬러 돌아간다(7단계 프레임 `85..187`). 쓰러진 원본에는 숨겨 둔 동안 [Use Ability (Dark Swarm)](reference.md#dat-orders-119)과 [Orders.dat - Animation](reference.md#eud-664d40)으로 정지 동작을 한 번 보내 출발선 안착 시 대기 자세로 매끄럽게 돌아오게 한다.
- 되감기 막바지에 왼쪽에서 하이 템플러 4기가 걸어 합류한다. 출발선에 닿으면 [Decloak](reference.md#dat-orders-110)으로 원본을 드러내고, [Movement Flags](reference.md#cunit-20)와 충돌·경로 제외·무적·명령 잠금 상태를 정리한 뒤 대기 오더와 [Button Set](reference.md#cunit-94)·[Current Button Set](reference.md#eud-68c14c)을 복구한다. 기존 1번 부대의 드라군 12기가 일제 사격하고, 합류한 하이 템플러 4기가 차례로 [Use Ability (Psionic Storm)](reference.md#dat-orders-142)을 한 번씩 쓴다.

```eps
// 되감기 한 틱 이동: 1×1 건물 크기 동안 오더 155로 정확한 이전 좌표 배치
function place(i, pos) {
    const e = uE[i];
    dwwrite_epd(e + 0x58 / 4, pos);                 // Order Target X/Y
    maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);         // Order Queue Timer = 0
    maskwrite_epd(e + 0x4C / 4, 155 << 8, 0xFFFFFF00); // Main Order ID = 155
}
```

## 주의 사항
- **전투 기록 버퍼 크기만큼만 되감을 수 있다.** 시연은 최대 56기·300틱 분량의 좌표·체력·실드·방향·보행 배열을 쓰므로, 긴 전투를 되감으려면 버퍼 길이나 기록 간격을 맞춰 설계해야 한다.
- **표와 타일셋 값은 같은 틱 안에서 곧바로 복원한다.** 1틱짜리 그림을 찍을 때 바꾼 [Tileset](reference.md#game-ec)과 이미지·유닛 표를 즉시 되돌리지 않으면 다른 유닛의 그래픽이나 충돌 판정이 어긋난다.
- **첫 교전과 반격에는 무대 연출 조정이 들어간다.** 두 길에서 실제 사격과 첫 피격을 확인한 뒤 전열별 피해와 전사 시점을 맞췄고, 반격 구간에서 조정한 무기 피해·사거리도 전투 후 모두 원판 값으로 되돌린다.
- **멀티플레이에서는 키 입력을 동기 채널로 넘긴다.** 원본 숨김·역배치·표 수정은 모두 동기 상태이며, 시연의 `[J]` 키는 [Virtual Key Array](reference.md#eud-596a18)에서 읽는 1인 체험용 로컬 입력이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
