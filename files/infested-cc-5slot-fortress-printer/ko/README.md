# 성큰·스포어를 찍어내는 감염된 커맨드 센터

## 영상 설명
사막 무대 왼쪽에 해처리, 오른쪽에 감염된 커맨드 센터, 더 오른쪽에 적 히드라리스크 덴이 있고 드론은 없다. 아래 HUD는 현재 단계의 대기열 수, 완공 탑 수, 남은 적 수를 보여 준다.

- **해처리 대조**: 같은 변태 버튼과 변태 방지 처리를 적용한 해처리에 성큰·스포어 5채를 넣으면 대기열 5칸이 차지만 642틱까지 생산 객체가 생기지 않는다.
- **첫 기지 생산과 방어**: 감염된 커맨드 센터에 5채를 넣으면 둘레 빈땅에 성큰 3채와 스포어 2채를 차례로 사출한다. 성큰과 스포어를 합쳐 3채 이상 완공되면 적 저글링 16기와 뮤탈리스크 6기가 몰려오며(`[J]`로 먼저 부를 수 있다), 갓 뽑힌 탑들이 공격을 막아 낸다.
- **이동 재착륙과 추가 생산**: 방어 뒤 감염된 커맨드 센터가 이륙해 동쪽 적 히드라리스크 덴 앞마당에 내려앉아 방어탑 3채를 더 뽑아 덴을 무너뜨린다. `[L]`을 누르면 처음부터 다시 시작한다.

## 개념
```
 ① 건물 변태 버튼 ── [s_button Offset]에 성큰·스포어 변태 버튼을 연결해 5칸 대기열에 적재
        │
        ▼
 ② 변태 방지 주차 ── 유휴 시 주 오더를 43으로 두고 타이머를 8로 고정 (150틱 타이머 재분배 1틱만 해제)
        │
        ▼
 ③ 생산 보조 오더 ── 보조 오더 38(Train) 실행 · 저그 건물 중 감염된 커맨드 센터(130)만 통과
        │
        ▼
 ④ 탑 사출·상태창 ── 성큰·스포어의 건물·점막 비트를 끄고, 진행 중 맨 앞 칸을 코쿤(59)으로 바꿔 게이지 표시
```

### ① 변태 버튼 적재와 자기 변태 차단
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

저그 건물의 변태 버튼 동작은 클릭한 대상을 5칸 [Build Queue 1](reference.md#cunit-98)에 넣고 자원을 차감한다. 이어서 건물 자신에게 오더 43([Building Morph](reference.md#dat-orders-43))을 내리는데, 이미 [Main Order ID](reference.md#cunit-4d)가 `43`이면 같은 오더를 다시 넣지 않는다.
- 유휴 착지 건물의 [Main Order ID](reference.md#cunit-4d)를 `43`으로 미리 주차해 두고, 매 프레임 [Order Queue Timer](reference.md#cunit-85)를 `8`로 채워 두면 자기 변태 단계가 실행되지 않은 채 버튼 클릭마다 대기열 5칸만 차곡차곡 쌓인다.
- 엔진은 [Game Frame Counter](reference.md#game-14c) 기준 150프레임마다 모든 유닛의 오더 타이머를 새로 나누어 주며 8기 중 1기에 `0`을 배정한다. 재분배 직전 프레임(`frame % 150 == 7`)에 `beginFrame()`이 `dealing = 1`로 표시하고 성큰·스포어의 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `0`(항상 거부)으로 잠근다. 이어서 `feed()`가 주차해 둔 오더 `43`을 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 바꾼다. 다음 프레임에 `beginFrame()`이 표시를 지우고 요구 조건을 복구하면 `feed()`가 착지한 유휴 건물에 오더 `43`을 다시 건다.
- 평상시 요구 조건은 [Unit Reqs data](reference.md#eud-514178) 안의 땅 위 착지 조건(`0xFF05, 0xFFFF`)을 가리키게 해, 공중에 뜬 동안에는 변태 주문을 받지 않게 막는다.

```eps
function beginFrame() {
    if (dwread(GAME_FRAME) % DEAL_EVERY == DEAL_NEXT) {
        dealing = 1;
        wwrite(REQ_START + UID_SUNKEN * 2, REQ_NEVER);
        wwrite(REQ_START + UID_SPORE * 2, REQ_NEVER);
    } else if (dealing != 0) {
        dealing = 0;
        wwrite(REQ_START + UID_SUNKEN * 2, towerList);
        wwrite(REQ_START + UID_SPORE * 2, towerList);
        SetMemoryX(CARD_SHOWN, SetTo, 0xFFFF, 0xFFFF);
    }
}
```

### ② 저그 건물 중 감염된 커맨드 센터만 통과하는 생산 줄
→ 개념 카드: [생산 대기열](concepts/build-queue.md)

대기열에 주문이 들어오면 착지 상태([Status Flags](reference.md#cunit-dc) `0x02`)에서 [Secondary Order State](reference.md#cunit-e2)를 `0`으로 비우고 [Secondary Order ID](reference.md#cunit-a6)에 오더 38([Train (Normal)](reference.md#dat-orders-38))을 건다.
- 오더 38의 종족 검사는 일반 저그 건물을 거부하지만, 저그 판정을 유지한 건물 가운데 감염된 커맨드 센터(`130`)만 예외로 통과한다. 같은 변태 버튼과 주차 코드를 단 해처리(`131`)는 대기열 5칸이 차도 [Unit beingBuilt](reference.md#cunit-ec)가 끝내 생기지 않는다.
- 맵 시작 때 성큰(`146`)과 스포어(`144`)의 [Units.dat - Advanced Flags](reference.md#eud-664080)에서 건물 비트(`0x00001`)와 점막 요구 비트(`0x20000`)를 꺼 둔다. 건물 비트가 꺼진 대상은 일반 생산 유닛처럼 자라는 동안 숨겨졌다가 완공 순간 공장 둘레 빈땅을 찾아 사출된다.
- 방어탑의 초기 오더([Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268))도 오더 18([Guard (Building)](reference.md#dat-orders-18))로 바꿔 사출 직후 바로 주변 적을 쏘게 만든다.

```eps
function openTower(uid) {
    dwwrite(UNIT_FLAGS + uid * 4, dwread(UNIT_FLAGS + uid * 4) & (0xFFFFFFFF - IS_BUILDING - NEEDS_CREEP));
    bwrite(COMPUTER_ORDER + uid, ORD_GUARD);
    bwrite(HUMAN_ORDER + uid, ORD_GUARD);
    wwrite(REQ_START + uid * 2, towerList);
}
```

### ③ 상태창 대기열 표시 — 코쿤 아이콘으로 5칸 게이지 열기
원판 상태창은 대기열 맨 앞([Build Queue 1](reference.md#cunit-98) + [Build Queue Slot](reference.md#cunit-a4)) 번호가 `105` 이하인 이동 유닛일 때만 5칸 생산 줄과 진행 막대, 취소 버튼을 그린다.
- 오더 38은 생산 객체([Unit beingBuilt](reference.md#cunit-ec))를 처음 만들 때 맨 앞 칸 번호를 한 번만 읽는다. 객체가 생긴 뒤 맨 앞 칸을 코쿤(`59`)으로 바꿔 쓰고 [Current Button Set](reference.md#eud-68c14c)을 `0xFFFF`로 갱신하면 실제 생산 대상은 성큰·스포어로 유지된 채 상태창에 5칸 줄과 게이지가 정상 표시된다.
- 다음 탑으로 넘어가는 1프레임 사이에는 [Selection Status Refresh Flag](reference.md#eud-59723c)을 `0`으로 막아 화면 깜빡임을 줄인다.

```eps
function showQueue(u, refused) {
    if (isAlive(u) == 0 || hasWork(u) == 0) return;
    var front = u + 0x98 + bread(u + 0xA4) * 2;
    if (wread(front) <= LAST_MOVABLE) return;
    if (dwread(u + 0xEC) != 0 || refused != 0) {
        wwrite(front, UID_COCOON);
        SetMemoryX(CARD_SHOWN, SetTo, 0xFFFF, 0xFFFF);
    } else dwwrite(PANE_DRAW, 0);
}
```

## 주의 사항
- **성큰·스포어의 전역 플래그와 초기 오더는 맵 전체에 같이 적용된다.** 맵 시작 때 꺼 둔 건물·점막 요구 비트와 경계 오더는 같은 맵의 모든 플레이어와 기존·추가 방어탑에 함께 적용된다.
- **시연의 빠른 생산과 전투 연출에는 별도 수치 조정이 들어간다.** 영상 길이를 맞추려 두 탑의 [Units.dat - Build Time](reference.md#eud-660428)을 `16`프레임으로, 성큰의 [Weapons.dat - Cooldown](reference.md#eud-656fb8)을 `18`과 적 전용 [Weapons.dat - Effect](reference.md#eud-6566f8) 반지름 `40`으로, 저글링·뮤탈리스크 체력을 `20`·`15`로 낮췄고, 비행 중 속도와 [Flingy.dat - Halt Distance](reference.md#eud-6c9930)도 높여 두었다.
- **감염된 커맨드 센터에는 랠리 포인트를 찍지 않는다.** 사출된 성큰·스포어는 걸을 수 없는 방어탑이므로 집결지 이동 명령을 주지 않는다.
- **명령 카드와 요구 조건 표는 동기 구간에서 고친다.** [s_button Offset](reference.md#eud-5187e8)과 요구 조건 변경, `feed()`는 모든 플레이어가 같은 프레임에 실행하고, 시연의 `[J]`·`[L]` 입력은 혼자 체험하는 로컬 키([Virtual Key Array](reference.md#eud-596a18))를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
