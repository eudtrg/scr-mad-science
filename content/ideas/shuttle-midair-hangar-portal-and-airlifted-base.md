# 캐리어와 전함·지뢰를 태우는 수송선

> 탑승 공간 4바이트와 스파이더 마인 오더 중단 허용 1바이트를 열면 셔틀이 캐리어 3대를, 드랍십이 배틀크루저·가디언 8대나 스파이더 마인 8기를 싣는다. 캐리어를 태우면 인터셉터가 빈 하늘로 돌아가 격납고를 채운 뒤 하차 지점에서 쏟아진다.

![시연 영상](result/video.mp4)

## 영상 설명
2타일 해협으로 나뉜 두 섬의 정글 무대다. 하단 HUD는 현재 장면의 탑승 수, 격납고 수, 적 처치 수를 보여 주며 단축키로 세 장면을 오간다.

- `[H]` **캐리어 격납고 포털**: 왼쪽 섬에서 인터셉터 24기를 보유한 캐리어 3대가 미끼 울트라리스크를 상대로 최대 17기까지 출격시킨 뒤 셔틀 1대에 모두 탑승한다. 셔틀이 동쪽으로 건너가는 동안 16기가 돌아와 격납 합계가 24기로 차오르고, 오른쪽 섬에 하차한 캐리어 3대가 인터셉터를 16기 이상 쏟아 내 적 기지를 공격한다.
- `[J]` **거대 함대 포켓 드랍**: 왼쪽 섬의 배틀크루저 4대와 가디언 4대를 드랍십 1대가 최대 8기 전부 태워 해협을 건너고, 오른쪽 적 기지 위에 한꺼번에 투하한다.
- `[K]` **스파이더 마인 융단 투하**: 드랍십이 왼쪽 섬의 살아 있는 스파이더 마인 8기를 실어 동쪽 해안에 차례로 투하하고, 행군해 오는 적 부대 앞을 지뢰밭으로 만든다.
- `[L]` **초기화** / `[O]` **표 원복 토글**: 현재 장면을 다시 세우거나 변경한 5바이트를 원래 값으로 되돌린다.

## 개념
```
 ① DAT 5바이트 열기
    Units.dat - Transport Space Required: 캐리어=2, 배틀크루저=1, 가디언=1, 마인=1
    Orders.dat - Can Be Interrupted:      오더 20(스파이더 마인 대기)=1
         │
         ▼ 원판 탑승 오더(92/94) 그대로 동작
 ② 셔틀 + 캐리어 3대 ── 탑승 중에도 외부 인터셉터가 모선으로 귀환 → 격납 수 증가 → 동쪽 하차 후 출격
 ③ 드랍십 + 전함 8대 ── 배틀크루저 4 + 가디언 4가 8/8칸을 채우고 공중 수송
 ④ 드랍십 + 마인 8기 ── 오더 20 중단 허용으로 살아 있는 마인이 직접 탑승·공중 투하
```

### ① 탑승 공간 4바이트 — 255로 막힌 공중 거함과 지뢰를 연다
→ 개념 카드: [탑승 칸과 보조 유닛](../../concepts/transport-and-subunits.md)

원판에서 캐리어(`72`), 배틀크루저(`12`), 가디언(`44`), 스파이더 마인(`13`)의 [Units.dat - Transport Space Required](ref:eud-664410)는 모두 `255`로 잠겨 있어 8칸 수송선에 탈 수 없다. 이 네 바이트를 각각 `2`, `1`, `1`, `1`로 바꾸면 원판 탑승 오더인 [Move/Enter Transport](ref:dat-orders-92)와 [Load Unit (Mobile Transport)](ref:dat-orders-94)가 그대로 열린다.
- 캐리어 3대는 `2 × 3 = 6`칸을 써 셔틀 1대에 여유 있게 타고, 배틀크루저 4대와 가디언 4대는 `1 × 8 = 8`칸으로 드랍십 1대를 가득 채운다.
- 탑승 상태는 엔진이 [Status Flags](ref:cunit-dc)의 탑승 비트(`0x40`)와 [Connected Unit](ref:cunit-80)으로 관리하므로 수송 중에는 매 프레임 건드리는 코드가 필요 없다.

```eps
// 탑승 요구량 4바이트 + 마인 오더 20 중단 허용 1바이트 (tech.eps)
const PATCH_UIDS   = [72, 12, 44, 13];  // 캐리어, 배틀크루저, 가디언, 스파이더 마인
const PATCH_VALUES = [2,  1,  1,  1];

function enableTransportSpacePatch() {
    for (var j = 0; j < 4; j++) {
        bwrite(SPACE_REQ_BASE + PATCH_UIDS[j], PATCH_VALUES[j]); // 0x664410
    }
    bwrite(ORDER_INTERR_BASE + ORDER_VULTURE_MINE, 1);           // 0x665040 + 20
}
```

### ② 캐리어 탑승 중 인터셉터 귀환 — 격납고가 공중에서 채워진다
캐리어가 수송선에 올라타면 지도에서 숨겨지지만, 이미 출격해 날고 있던 인터셉터는 모선 연결을 유지한다. 인터셉터가 귀환을 마치면 모선 캐리어의 [Carrier/Reaver - Out Hangar Count](ref:cunit-c9)가 줄고 [Carrier/Reaver - In Hangar Count](ref:cunit-c8)가 늘어난다.
- 시연에서는 3대가 탑승하기 전 최대 17기의 인터셉터가 외부에 전개돼 있었고, 탑승 뒤 16기가 돌아와 격납 합계가 24기로 채워졌다.
- 셔틀이 해협을 건너 동쪽 섬에 캐리어 3대를 내려놓으면 격납고에 모인 인터셉터들이 새 위치에서 그대로 출격해 적 기지를 공격한다.

### ③ 스파이더 마인의 다섯 번째 바이트 — 오더 20 중단 허용
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

스파이더 마인은 대기 상태의 [Main Order ID](ref:cunit-4d)가 [Script (Spider Mine)](ref:dat-orders-20)에 걸려 있고, 원판 [Orders.dat - Can Be Interrupted](ref:eud-665040) 값이 `0`이라 플레이어나 수송선의 탑승 명령을 받아들이지 않는다. 이 1바이트를 `1`로 열어야 스파이더 마인이 탑승 오더로 넘어간다.
- 시연의 3막에서는 첫 마인에 탑승이 걸리면 나머지 7기에도 [Move/Enter Transport](ref:dat-orders-92)를 반복 부여해 8기를 모두 싣고, 동쪽 투하 중 드랍십 체력을 보조하며 적 부대를 투하 지점으로 이동시킨다.

```eps
// 살아 있는 스파이더 마인에 원판 탑승 오더(92)를 넣는다 (tech.eps)
function orderBoard(passenger, transport) {
    if (!isAlive(passenger) || !isAlive(transport)) return 0;
    if ((dwread(passenger + 0xDC) & STATUS_BURROWED) != 0) return 0;
    dwwrite(passenger + 0x5C, transport);           // Order Target Unit
    wwrite(passenger + 0x58, wread(transport + 0x28));
    wwrite(passenger + 0x5A, wread(transport + 0x2A));
    bwrite(passenger + 0x4E, 0);
    bwrite(passenger + 0x4D, ORDER_ENTER_TRANS);    // 92
    bwrite(passenger + 0x85, 0);
    return 1;
}
```

## 주의 사항
- **전역 표 5바이트는 모든 플레이어가 같이 쓴다.** 캐리어·배틀크루저·가디언·스파이더 마인의 탑승 요구량과 오더 20 중단 허용은 모든 플레이어에 적용되므로, 쓰지 않을 때는 `restoreTransportSpacePatch()`로 원래 값(`255`·`0`)을 복원한다.
- **잠복 중인 스파이더 마인은 태우지 않는다.** `orderBoard()`처럼 [Status Flags](ref:cunit-dc)의 잠복 비트(`0x10`)가 꺼진 상태에서만 탑승 오더를 준다.
- **수송창에 그릴 유닛은 시연의 네 종류처럼 번호 105 이하에서 고른다.** 캐리어(`72`), 배틀크루저(`12`), 가디언(`44`), 스파이더 마인(`13`)은 수송창 선택과 하차가 정상 동작한다.
- **시연의 장면 전환 단축키는 싱글플레이용 로컬 키를 읽는다.** `[H]`·`[J]`·`[K]`·`[L]`·`[O]`는 [Virtual Key Array](ref:eud-596a18)를 직접 읽는다. 멀티플레이에서는 5바이트 패치와 탑승 명령을 모든 플레이어가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
