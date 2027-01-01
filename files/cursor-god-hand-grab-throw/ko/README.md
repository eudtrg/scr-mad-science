# 커서를 보며 유닛을 집어 던지는 4인 대난투

## 영상 설명
2×2로 분할된 네 개의 멀티플레이 창이 같은 전장을 동시에 비춘다. 네 구석에 각 플레이어(P1~P4)의 병력 11기씩(마린 8기·울트라리스크 1기·질럿 1기·드라군 1기, 총 44슬롯)이 배치되고 한가운데에는 즉사 타르 웅덩이가 놓여 있다. 하단 HUD는 누적 잡기·투척·웅덩이 처치·총 처치 수와 네 플레이어의 입력 수신 완료 표시(`4 Cursors Synced`)를 보여 준다.

- **실시간 4인 커서 공유**: 네 창 모두에서 P1~P4의 팀색 회전 고리 커서가 함께 움직이며, 유닛을 집어 올리면 해당 플레이어 색의 공중 거품이 따라붙는다.
- **잡기와 볼링 충격파**: 우클릭을 누르면 커서 반경 42픽셀 안의 지상 유닛을 공중으로 띄워 끌고 다니다가, 우클릭을 떼면 16틱 포물선 궤도로 던진다. 착지 시 폭발과 함께 울트라리스크는 반경 72픽셀(착지 피해 120), 일반 유닛은 반경 54픽셀(착지 피해 60) 안의 적을 사방으로 튕겨 날린다.
- **중앙 타르 웅덩이 투척**: 착지 지점이나 직접 투척 목표점이 중앙 타르 웅덩이 영역에 닿으면 폭발과 함께 즉시 제거되고, 적을 처치했을 때만 사용자 점수와 처치 수가 오르며 150틱 뒤 본진에서 같은 슬롯으로 재생성된다.

## 개념
```
 ① 4인 마우스 채널 (플레이어당 동맹 행 빈 8칸 × 2비트 = 16비트)
    로컬 마우스 (16px 격자 X·Y + 우클릭 비트 + 유효 비트) ──▶ 명령 0x0E 전송
    모든 창에서 수신 후 1/2 보간 ──▶ 팀색 고리(이미지 927)·거품(이미지 363) 이동
        │
        ▼ 우클릭 잡기 / 착지 충격 튕김 (총 44 전투원 슬롯 · 종별 대기열)
 ② 이륙 → 충돌 초기화 → 활주 → 착지 4단계
    Lift Off (Order 72) ─▶ Reset Collision (Order 150)
      ─▶ Movement State 9 속도 활주 (충돌 비트 해제, 포물선 높이 분리)
      ─▶ 착지 판정 (타르 웅덩이 즉사 / 충격파 튕김) ─▶ Land (Order 70 상태 2) 복귀
```

### ① 동맹 행 16비트 커서 채널 — 네 명의 마우스를 모든 창에 공유한다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

[Player Alliances](reference.md#game-e544)는 플레이어마다 12칸(칸당 2비트)을 가진다. P1~P4가 실제 플레이어인 4인 맵에서는 각 행의 뒤쪽 빈 8칸(`P5..P12`)을 합쳐 플레이어마다 16비트 동기 전송 채널을 열 수 있다.
- 로컬 창에서는 [Screen Coordinate X](reference.md#eud-628448)·[Screen Coordinate Y](reference.md#eud-628470)와 [Mouse Coordinate X](reference.md#eud-6cddc4)·[Mouse Coordinate Y](reference.md#eud-6cddc8), [Mouse Button State](reference.md#eud-6cddc0)의 우클릭 비트(`8`)를 읽어 `16`픽셀 격자(`X 7비트 + Y 7비트 + 우클릭 1비트 + 유효 1비트`)로 묶어 동맹 변경 명령(`0x0E`)으로 보낸다.
- 모든 창은 수신한 격자 좌표 쪽으로 매 프레임 절반씩 보간(`handX += (target - handX) / 2`)하며 커서를 부드럽게 이동시키고, [Sprites.dat - Image](reference.md#eud-666160)를 잠시 바꿔 생성한 팀색 고리(`927`)와 공중 거품(`363`)을 그 좌표로 옮긴다.

```eps
function sendHand(player) {
    if (getuserplayerid() != player) return;
    const mx = bound(dwread(SCREEN_X) + (dwread(MOUSE_X) & 0x3FFF), 720, 1327);
    const my = bound(dwread(SCREEN_Y) + (dwread(MOUSE_Y) & 0x1FFF), 736, 951);
    var v = (mx >> 4) | ((my >> 4) << 7) | 0x8000;
    if ((dwread(MOUSE_B) & RIGHT_BUTTON) != 0) v |= 0x4000;
    var links = v << 8; // 뒤쪽 빈 8칸(P5..P12)에 16비트 적재
    for (var p = 0; p < PLAYERS; p++) {
        links |= (bread(ALLIES + player * 12 + p) & 3) << (p * 2);
    }
    bwrite(packet, 0x0E);
    dwwrite(packet + 1, links);
    QueueGameCommand(packet, 5);
}
```

### ② 지상 유닛 이륙과 포물선 투척 — 오더 72·150·70과 상태 9 활주
→ 개념 카드: [flingy](concepts/flingy.md) · [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

지상 전투원을 공중으로 들어 올리기 위해 이륙 플래그와 그리기 고도를 유닛 종류 단위로 잠시 빌린 뒤, 네 단계를 차례로 밟는다.
- **이륙(`ST_LIFT`)**: 대상 종류의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 이륙 가능 비트(`0x20`)를 켜고 [Lift Off (Building)](reference.md#dat-orders-72)을 건다. 이 표는 종류별 공유이므로 구현에서는 한 틱에 한 종류(`liftedKind`)만 백업·이륙시키고 동시에 요청된 다른 종류는 8칸 대기열(`Q_SIZE`)과 슬롯 대기(`ST_SPILL`)에 넣었다가 다음 틱부터 순차 처리한다.
- **충돌 초기화(`ST_RESET`)**: 다음 틱에 이륙 비트를 복원하고 [Units.dat - Elevation Level](reference.md#eud-663150)을 공중 층(`17`)으로 잠시 올린 채 [Reset Collision (2 Units)](reference.md#dat-orders-150)을 걸어 땅의 그림자와 공중 본체를 분리한다.
- **활주와 투척(`ST_HELD` → `ST_FLY`)**: [Movement State](reference.md#cunit-97)를 `9`로 두고 [Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)에 다음 프레임까지의 변위를 직접 써 넣는다. [Status Flags](reference.md#cunit-dc)의 충돌 비트(`0x00100000`)를 매 틱 지워 벽과 유닛 위를 자유롭게 날며, 16틱 포물선 끝에 착지한다.
- **착지와 타르 웅덩이(`ST_TOUCH` → `ST_LAND`)**: 착지 위치나 투척 목표가 중앙 웅덩이 안이면 [Remove Timer](reference.md#cunit-110)를 `1`로 써서 즉시 제거한다. 그 밖의 착지에서는 충격파로 주변 적을 튕겨 올린 뒤 [Land (Drone)](reference.md#dat-orders-70) 상태 `2`로 그림자를 다시 붙이고 원래 보행 물리 값을 복원한다.

## 주의 사항
- **동맹 빈 칸을 쓰므로 최대 4인 맵에 맞는다.** P5~P12 8칸을 각 플레이어의 16비트 마우스 통로로 쓰기 때문에 8인 풀방에서는 빈 칸이 남지 않는다.
- **여러 종류를 동시에 집거나 튕기면 종류 수만큼 순차 대기한다.** 이륙 비트와 고도 백업이 한 종류씩 돌아가므로 두 종류가 겹치면 1틱, 네 종류가 한꺼번에 겹치면 마지막 종류는 최대 3틱 뒤에 이륙한다.
- **포탑·탑승·잠복·상태이상 유닛은 집지 않는다.** `canGrab()`이 건물·공중·잠복·탑승·보조 유닛 및 락다운·스테이시스·마엘스트롬 상태를 미리 제외한다.
- **HUD의 `4 Cursors Synced`는 네 플레이어의 입력 수신 완료 표시다.** 좌표는 16픽셀 격자로 전송된 뒤 각 창에서 동일하게 보간되며, HUD 처치 수는 150틱마다 재생성되는 전투원을 포함해 적을 제거한 누적 횟수다.
