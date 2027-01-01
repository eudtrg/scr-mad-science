# SCV 3기를 태워 가스를 캐는 자동 리파이너리

## 영상 설명
가스 `2500`이 든 리파이너리 두 채(`#1`, `#2`)와 광물 덩이 하나를 둔다. 하단 HUD는 각 리파이너리의 탑승 인원(`/3`), 채굴 배수(`0x`~`3x`), 남은 가스를 보여 주고, 건물 아래 가스 탱크 표시는 현재 일하는 SCV 수를 나타낸다.

- **광물 채광과 우클릭 탑승**: 왼쪽 SCV는 평소처럼 광물을 캐고, `#1`로 보낸 SCV 4기 중 3기는 우클릭만으로 탑승(`3/3`)하며 4번째는 밖에서 멈춘다. `#2`에는 1기가 탑승(`1/3`)한다.
- **3배 채굴과 벙커 UI 하차**: 12틱마다 1기당 가스 8씩 지급되어 `#1`(3기, 6주기 144 가스)이 `#2`(1기, 6주기 48 가스)의 정확히 3배를 캔다. `#1`의 초상화를 누르면 1기만 내리고(`3/3 → 2/3`), 전원 하차 버튼을 누르면 남은 2기도 모두 내린다(`2/3 → 0/3`).
- **적 습격과 선제 대피**: 오른쪽 화면 밖에서 적 드라군 3기가 다가오면 경보 시점에 `#2`의 가스 지급을 멈추고 승객을 하차시켜 SCV 5기를 안전 구역으로 대피시킨다. 이어 `#2`가 파괴되면 원래 베스핀 가이저가 드러나고 가스 생산은 멈춘 채 유지된다.

## 개념
```
 ① 표 개조       ── 리파이너리 수송 칸 3 · 벙커 상태창/버튼셋 복사 (SCV 우클릭 무수정)
        │
        ▼
 ② 대기열 넘기기 ── Resource - Is Being Harvested를 1로 유지 → 도착한 SCV가 대기열에 들어감
        │            첫 일꾼만 떼어 Move/Enter Transport(92)로 넘겨 실제 승객으로 전환
        ▼
 ③ 집계·지급     ── 건물 중앙 작은 로케이션 Bring(Exactly, k)로 인원 파악
        │            12틱마다 Resource Count에서 8×k 차감 후 SetResources로 가스 지급
        ▼
 ④ 원판 하차     ── 벙커 상태창 초상화 개별 하차 · Unload All(111) 전원 하차·대피
```

### ① 수송 칸과 벙커 UI 이식 — SCV 광물 채광은 손대지 않는다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [명령 카드](concepts/button-set.md)

테란 리파이너리(`110`)의 [Units.dat - Transport Space Provided](reference.md#eud-660988)에 `3`을 쓰고, 테란 벙커(`125`)의 [Unit Information](reference.md#eud-5193a0)·[s_button Offset](reference.md#eud-5187e8) 12바이트씩을 리파이너리 칸에 복사한 뒤 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 명령 카드를 갱신한다.
- SCV의 [Units.dat - Right-click Action](reference.md#eud-662098)은 건드리지 않으므로 광물 채광은 원판 그대로 동작하고, 리파이너리 우클릭도 자연스럽게 건물 앞으로 이동한다.

```eps
function copyPanel(base) {
    for (var n = 0; n < 12; n += 4) dwwrite(base + 110 * 12 + n, dwread(base + 125 * 12 + n));
}
function install() {
    bwrite(0x660988 + 110, 3);      // Units.dat - Transport Space Provided
    copyPanel(0x5193A0);            // Unit Information (벙커 상태창)
    copyPanel(0x5187E8);            // s_button Offset (벙커 명령 카드)
    wwrite(0x68C14C, 0xFFFF);       // Current Button Set 갱신
}
```

### ② 점유 잠금과 대기열 넘겨받기 — 도착한 SCV만 승객으로 바꾼다
→ 개념 카드: [현재 오더](concepts/current-order.md)

매 틱 `arrivals(r)`는 리파이너리의 점유 표시인 [Resource - Is Being Harvested](reference.md#cunit-d3)를 `1`로 유지한다. 엔진은 이미 채취 중인 건물로 판단해 도착한 SCV를 대기열에 넣는다. 함수는 별도로 대기열 머리를 읽어 첫 SCV를 탑승 처리로 넘긴다.
- `board(r, w)`는 대기열 머리의 첫 일꾼만 떼어 다음 일꾼(`tail`)을 새 머리로 잇고, 그 SCV의 [Order Target Unit](reference.md#cunit-5c)에 리파이너리를 넣은 뒤 [Main Order State](reference.md#cunit-4e)·[Order Queue Timer](reference.md#cunit-85)를 `0`으로 비우고 [Main Order ID](reference.md#cunit-4d)를 `92`([Move/Enter Transport](reference.md#dat-orders-92))로 바꾼다.
- 3기까지는 실제 승객으로 탑승하며([Connected Unit](reference.md#cunit-80)이 리파이너리, [Status Flags](reference.md#cunit-dc) `0x40` 켜짐), 4번째 SCV는 탑승에 실패해 밖에서 [Guard (Player)](reference.md#dat-orders-3) 상태로 멈춘다.

```eps
function board(r, w) {
    if (!worker(w) || dwread(w + 0xD0) != r || dwread(w + 0xD4) != 0) return 0;
    var tail = dwread(w + 0xD8);
    if (tail && (!worker(tail) || dwread(tail + 0xD4) != w || dwread(tail + 0xD0) != r)) return 0;
    dwwrite(r + 0xD4, tail);
    if (tail) dwwrite(tail + 0xD4, 0);
    dwwrite(w + 0xD0, 0); dwwrite(w + 0xD4, 0); dwwrite(w + 0xD8, 0);
    dwwrite(w + 0x5C, r);           // Order Target Unit = 리파이너리
    bwrite(w + 0x4E, 0); bwrite(w + 0x85, 0);
    bwrite(w + 0x4D, 92);           // Main Order ID = Move/Enter Transport
    return 1;
}
```

### ③ 중앙 영역 집계와 12틱 가스 지급 · 원판 하차
탑승한 SCV는 좌표가 리파이너리 중심으로 묶이므로, 건물 중앙의 작은 로케이션에서 `Bring(P1, Exactly, 3/2/1/0, 7, loc)`으로 인원 `k`를 읽는다.
- 12틱마다 `collect(r, k)`가 [Resource - Resource Count](reference.md#cunit-d0)에서 `8 × k`(남은 양 상한)를 빼고 `SetResources`로 [Player Gas](reference.md#game-30)를 지급한다.
- 벙커 UI로 초상화 개별 하차와 전원 하차가 바로 동작하며, 습격 경보 때는 `evacuate(r)`가 [Unload Unit (Transport)](reference.md#dat-orders-111)을 넣어 승객을 대피시키고 지급을 중단한다.

```eps
function collect(r, k) {
    if (!k || k > 3) return 0;
    var rem = wread(r + 0xD0);      // Resource - Resource Count
    var gain = 8 * k;
    if (gain > rem) gain = rem;
    wwrite(r + 0xD0, rem - gain);
    SetResources(P1, Add, gain, Gas);
    return gain;
}
```

## 주의 사항
- **전역 표 수정은 맵의 모든 테란 리파이너리에 함께 적용된다.** [Units.dat - Transport Space Provided](reference.md#eud-660988)·[Unit Information](reference.md#eud-5193a0)·[s_button Offset](reference.md#eud-5187e8) 변경은 공유되므로 원판 가스 채취 리파이너리와 섞어 쓰지 않는다.
- **중앙 로케이션은 외부 SCV가 겹치지 않는 배치로 쓴다.** `Bring`은 건물 중앙의 탑승 승객과 그 작은 영역에 들어온 일반 SCV를 함께 세므로, 외부 SCV를 배제하는 배치와 `Exactly` 비교를 함께 쓴다.
- **가스는 원판 채취 오더가 아니라 맵 트리거가 12틱마다 지급한다.** [Resource - Resource Count](reference.md#cunit-d0) 차감과 [Player Gas](reference.md#game-30) 지급을 한 함수에서 처리하고, 대피 경보나 파괴 시 지급을 즉시 멈춘다.
- **완성된 리파이너리와 유효한 SCV인지 확인한 뒤 대기열을 푼다.** [Status Flags](reference.md#cunit-dc) 비트 0(완성)과 아군 SCV 주소를 먼저 검사한다.
- **멀티플레이에서는 모든 클라이언트가 같은 프레임에 실행한다.** 수송 정원·탑승·자원 지급 모두 동기 상태이므로 로컬 플레이어 분기 안에서 호출하지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
