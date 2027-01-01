# 산성 포자 네 겹에 멀리서 달려드는 적 AI

## 영상 설명
위쪽(3겹 대조군, P2)과 아래쪽(4겹 실험군, P3) 두 레인이 완전히 같은 배치다. 각 레인 왼쪽에서는 파란 사이언스 베슬이 빨간 드론을 [Follow](reference.md#dat-orders-49)로 따라가고 노란 디바우러가 베슬에 산성 포자를 쏜다. 오른쪽 약 14~17타일(456~538픽셀) 거리에는 컴퓨터 조종 히드라리스크 5기와 뮤탈리스크 6기(총 11기)가 대기한다.

- `[J]` **실행**: 두 레인 베슬에 산성 포자를 3겹까지 차례로 쌓고 약 2초간 멈춘다. 3겹에서는 위·아래 부대 모두 움직이지 않는다. 이어 아래쪽 디바우러만 4번째 포자를 쏘면 아래쪽 히드라 5기와 뮤탈 6기가 전부 달려들어 아래쪽 베슬을 격추한다. 위쪽 부대는 3겹인 채 끝까지 제자리에 남는다.
- `[L]` **초기화**: 두 레인의 유닛과 포자 상태를 처음부터 다시 배치한다.
- 하단 HUD는 3겹 대기 구간에서 위쪽 이동 수(4px 초과)와 아래쪽 돌격 수(왼쪽 120px 초과)를 보여 주고, 4겹 이후에는 아래쪽 돌격 수(`Charged N/11`)를 표시한다.

## 개념
```
 일반 주 오더 주기 처리 (보통 9프레임마다 Order Queue Timer가 0에 도달)
     │
     ▼
 ① 포자 겹수 검사 ── Acid Spore Count가 3 이하이면 통과 · 4 이상이면 광역 경보 진입
     │
     ▼
 ② 표적 소유 확인 ── 베슬의 Order Target Unit이 적대 컴퓨터(P2/P3) 소유 드론
     │
     ▼
 ③ 두 반경 탐색 ── 사방 640px(20타일, 지상+공중) · 사방 1,280px(40타일, 공중)
     │
     ▼
 ④ 컴퓨터 부대 출격 ── AI Data 보유 · 적대 · Auto-Target 비어 있음 · 공격 가능 조건 통과 시 돌격
```

### ① 4겹 문턱과 주기 검사 — 세 겹과 네 겹 사이에 숨은 분기가 갈린다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md) · [현재 오더](concepts/current-order.md)

엔진은 일반 주 오더 처리에서 유닛의 [Order Queue Timer](reference.md#cunit-85)가 `0`이 될 때 카운터를 `8`로 다시 채우며(통상 9프레임 주기) [Acid Spore Count](reference.md#cunit-126)를 확인한다.
- 3겹 이하에서는 경보를 보내지 않지만 **4겹 이상**이면 광역 경보 루틴을 부른다.
- 이 경보는 포자 수나 AI 표적을 직접 덮어쓰지 않고 순정 엔진 규칙만으로 발동한다. 행동 불가 상태이거나 특정 공격 대기 예외로 주기 처리를 건너뛰는 프레임에는 검사도 넘어간다.

```eps
// tech.eps는 순수 읽기 전용으로 포자 겹수·Follow·표적 상태만 읽는다
function getAcidSporeCount(u) {
    if (!isAliveUnit(u)) return 0;
    return bread(u + 0x126);      // Acid Spore Count
}
function isFollowingTarget(u, target) {
    if (!isAliveUnit(u) || !isAliveUnit(target)) return 0;
    if (bread(u + 0x4D) != ORDER_FOLLOW) return 0;
    if (dwread(u + 0x5C) != target) return 0;
    return 1;
}
```

### ② 20타일·40타일 이중 탐색과 수신 조건
4겹 경보가 뜨면 포자 맞은 유닛 좌표를 중심으로 두 개의 정사각형 영역을 차례로 훑는다.
- 첫 번째 영역은 사방 **640픽셀(20타일)**로 지상·공중 컴퓨터 유닛을 모두 찾는다.
- 두 번째 영역은 사방 **1,280픽셀(40타일)**로 공중 컴퓨터 유닛만 추가로 찾는다. 시연에서 약 14~17타일 떨어진 히드라 5기와 뮤탈 6기는 모두 1차 20타일 반경 안에 들어 함께 반응한다.
- 영역 안에 있더라도 [AI Data](reference.md#cunit-134)가 붙어 있고([Script (Computer)](reference.md#dat-orders-156) 대기 상태), 포자 맞은 유닛과 적대 관계이며, 현재 [Auto-Target Unit](reference.md#cunit-7c)이 비어 있고 대상 유닛을 공격할 수 있는 컴퓨터 유닛만 표적을 받는다.

### ③ 무장 없는 베슬이 경보를 켜는 조건 — Follow가 Order Target을 채운다
경보가 상대 컴퓨터 부대에 닿으려면 포자 맞은 유닛의 [Order Target Unit](reference.md#cunit-5c)이 그 컴퓨터 플레이어 소유 유닛을 가리켜야 한다.
- 시연에서는 무기가 없는 P1 사이언스 베슬에게 적 컴퓨터(P2/P3) 소유 드론을 대상으로 원판 [Follow](reference.md#dat-orders-49) 명령을 내린다.
- 드론은 피해를 입지 않으므로 일반 피격 경보는 울리지 않지만, 베슬의 [Order Target Unit](reference.md#cunit-5c)은 적 드론을 계속 가리킨다. 덕분에 3겹까지는 완전히 조용하다가 4겹이 되는 순간에만 4겹 경보가 단독으로 드러난다.

```eps
// 대기 중 컴퓨터 AI 판정: Guard AI가 붙은 유휴 부대는 오더 156을 유지한다
function hasComputerAI(u) {
    if (!isAliveUnit(u)) return 0;
    if (bread(u + 0x4D) == ORDER_COMPUTER_AI) return 1; // Script (Computer)
    return 0;
}
```

## 주의 사항
- **맵 전체가 아니라 사방 20타일(지상·공중)과 40타일(공중) 안에서만 반응한다.** 그 바깥에 있는 컴퓨터 부대는 4겹을 맞아도 움직이지 않는다.
- **이미 다른 자동 표적이 잡힌 컴퓨터 유닛은 대상에서 빠진다.** [Auto-Target Unit](reference.md#cunit-7c)이 비어 있고 대공·대지 공격이 가능한 컴퓨터 유닛([AI Data](reference.md#cunit-134) 보유)만 경보를 받아들인다.
- **지상 유닛은 20타일, 공중 유닛은 40타일 상한이 다르다.** 21~40타일 구간에서는 공중 부대만 달려들고 지상 부대는 제자리에 남는다.
- **시연 맵의 EUD는 무대 연출과 계측에만 쓴다.** 포자 반응 자체는 순정 엔진 규칙이지만, 디바우러 사격 박자 조절([Air Weapon Cooldown](reference.md#cunit-56)), P4~P6 [Player Type](reference.md#player-08) 인간 전환, 화면 밖 앵커 무적([Status Flags](reference.md#cunit-dc))과 HUD 표시에 EUD를 사용한다.
- **플레이어와 컴퓨터 부대 사이의 [Player Alliances](reference.md#game-e544)와 [Guard (Normal)](reference.md#dat-orders-2) → [Script (Computer)](reference.md#dat-orders-156) 초기 상태가 맞아야 한다.** 인간 플레이어 유닛이나 경비 AI가 없는 유닛은 경보를 받지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
