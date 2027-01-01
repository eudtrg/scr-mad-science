# 한 부대에 공존하는 초록·황금·진홍·검정 선택원

## 영상 설명
설원 지형에 같은 아군 P1 파란 드라군 12기를 3기씩 4열로 세우고, 오른쪽에 적 P2 파일런 1기를 둔다. 하단 HUD는 현재 선택된 드라군 수(`/12`)와 다음 조작 안내를 보여 준다.

- **4색 선택원 조립**: 첫 열 3기를 드래그해 초록 선택원으로 고른 뒤, `Shift + 드래그`로 둘째·셋째·넷째 열을 차례로 더한다. 소유권이나 동맹은 한 번도 바뀌지 않고 하단 선택창에도 초록 와이어프레임 12칸이 그대로 남지만, 발밑에는 초록·황금·진홍·검정 선택원이 3기씩 공존한다.
- **대열 행군과 초록 표적 고리**: 12기를 한 부대로 우클릭해 이동해도 4색 선택원이 그대로 따라온다. 이어 오른쪽 적 파일런을 우클릭하면 아군 색인 초록 표적 고리가 잠깐 깜빡인 뒤, 드라군 12기가 일제 사격으로 파일런을 파괴하고도 4색 선택원 12개를 모두 유지한다.

## 개념
```
 선택원 색표 (Player Selection Circle Colors)
   0 = 초록 · 1 = 황금 · 2 = 진홍 · 3 = 표 밖(설원 시연에서 검정)
        │
 ① 스냅샷 원리    ── 선택원 이미지가 생성되는 순간 색 번호를 복사해 둔다
        │            색 번호만 나중에 바꿔도 이미 붙은 선택원은 변하지 않는다
        ▼
 ② Shift 보존     ── Shift+드래그로 새 열을 더하면 엔진이 앞 열 선택원도 다시 만든다
        │            버튼을 떼는 순간만 앞 열의 Sprite를 숨은 맵 리빌러로 2틱 돌려 기존 원을 지킨다
        ▼
 ③ 적 표적 반전   ── 12기 선택 완료 시 P2 색 번호를 0(초록)으로 전환
                     적 파일런 우클릭 시 초록 고리 점멸 · 첫 피해(또는 600틱)에 원복
```

### ① 선택원 색 스냅샷과 4번째 색(검정)
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

유닛 발밑의 선택원 색상은 유닛이 태어날 때 고정되는 값이 아니라, 선택원 이미지가 새로 생성되는 순간 [Player Selection Circle Colors](reference.md#game-2c7a)에서 소유 플레이어의 1바이트 색 번호를 읽어 스냅샷한다.
- 원판 선택원 색표는 `0`(초록)·`1`(황금)·`2`(진홍) 세 묶음으로 되어 있다. 이미 화면에 붙은 선택원은 이후 플레이어 색 번호를 바꿔도 새 색으로 다시 칠해지지 않는다.
- 표의 다음 번호인 `3`을 넣고 넷째 열을 고르면 이 설원 시연에서 검정 선택원으로 그려진다(HD 대표 픽셀 `(0,0,0)`, SD 표본 `(9,9,9)`).
- 진홍(`2`)과 검정(`3`) 선택원을 단 열에서는 유닛 바로 아래의 월드 체력 막대가 그려지지 않지만, 하단 선택창의 초록 와이어프레임 12칸과 부대 조종은 그대로 유지된다.

### ② Shift+드래그 보존 — 앞 열 스프라이트만 2틱 우회한다
한 부대에 4색을 공존시키려 할 때 걸림돌은 `Shift + 드래그`다. 새 열을 부대에 추가하는 순간 엔진이 앞서 선택한 열의 선택원까지 현재 색 번호로 새로 그려 버리기 때문이다.
- 시연은 앞쪽 9기의 드라군과 같은 좌표에 보이지 않는 P1 맵 리빌러(`101`) 9기를 미리 배치하고, 각 드라군의 원래 [Sprite](reference.md#cunit-0c)(`original`)와 대응하는 맵 리빌러의 [Sprite](reference.md#cunit-0c)(`proxy`)를 저장해 둔다.
- `Shift + 드래그`로 마우스 왼쪽 버튼을 떼는 시점([Mouse Button State](reference.md#eud-6cddc0)·[Mouse Coordinate Y](reference.md#eud-6cddc8))에 맞춰, 이미 선택된 앞 열 드라군들의 [Sprite](reference.md#cunit-0c)만 2틱 동안 `proxy`로 바꿔 끼운다.
- 엔진의 선택원 갱신은 보이지 않는 `proxy` 쪽으로 빠지고, 원래 보이는 드라군 스프라이트에는 예전 색의 선택원이 그대로 남는다. 2틱 뒤 `assign(0)`으로 원래 [Sprite](reference.md#cunit-0c)를 돌려놓으면 아군 P1 소유와 12기 부대를 유지한 채 4색 선택원이 공존한다.

```eps
// Shift+드래그 해제 순간, 이미 고른 앞 열(0..n*3-1)만 숨은 맵 리빌러 스프라이트로 잠깐 돌린다
function assign(n) {
    if (held == n) return;
    for (var j = 0; j < 9; j++) {
        const u = unitAt[j];
        const body = original[j];
        const helper = proxy[j];
        if (body == 0 || helper == 0 || body == helper ||
            bread(u + 0x4C) != 0 || wread(u + 0x64) != 66 ||
            dwread(spare[j] + 0x0C) != helper) { faults++; continue; }
        var expected = body;
        if (j < n * 3) expected = helper;
        dwwrite(u + 0x0C, expected);        // Sprite 임시 우회 또는 복원
    }
    held = n;
}
```

### ③ 적 파일런 초록 표적 고리와 대열 유지
[Player 1 Selection Group](reference.md#eud-6284e8)에 드라군 12기가 모두 채워지면(`selected == 12`), 시연은 P1 색 번호를 `0`으로 되돌리는 동시에 적 P2의 [Player Selection Circle Colors](reference.md#game-2c7a) 바이트(`0x581D6B`)도 `0`으로 바꿔 둔다.
- 그 상태에서 적 파일런을 우클릭하면 공격 명령이 정상으로 들어가지만, 새로 생성되는 표적 확인 고리는 P2의 색 번호 `0`을 스냅샷해 아군 초록 고리로 깜빡인다.
- 파일런의 [Shield Points](reference.md#cunit-60)가 처음 깎이거나 600틱에 닿으면 P1·P2 색 번호를 모두 저장해 둔 원래 값으로 복원한다. 시연 대열이 뭉치지 않고 바로 사격하도록 함께 조절한 드라군의 [Units.dat - Seek Range](reference.md#eud-662db8)와 [Weapons.dat - Maximum Range](reference.md#eud-657470)도 파일런 파괴 또는 600틱에 원복한다.

```eps
// 선택 수에 따라 P1 색 번호(0->1->2->3)를 올리고, 12기 완성 시 P2 색 번호를 0(초록)으로 전환
if (selected == 3) nextColor = 1;
if (selected == 6) nextColor = 2;
if (selected == 9) nextColor = 3;
if (selected == 12) { complete = 1; bwrite(T.P2_COLOR, 0); }
if (complete) nextColor = 0;
if (nextColor > 0 && (bread(LEFT_BUTTON) & 2) != 0 && dwread(CURSOR_Y) > 155) {
    T.assign(nextColor);
    heldUntil = tick + 2;
}
bwrite(T.P1_COLOR, nextColor);
```

## 주의 사항
- **진홍·검정 선택원을 단 열은 유닛 아래 월드 체력 막대가 보이지 않는다.** 하단 선택창의 초록 와이어프레임 12칸과 선택·이동·공격은 그대로 동작하지만, 화면 위 개별 체력바 표시가 필요한 유닛에는 초록(`0`)·황금(`1`)만 쓴다.
- **표 밖 번호 `3`은 정식 등록 색이 아니다.** 원판 선택원 색표는 `0`·`1`·`2` 세 묶음이며, 번호 `3`은 이 설원 시연의 HD에서 `(0,0,0)`, SD에서 `(9,9,9)` 검정으로 그려진다.
- **바꾼 색 번호와 전투 표는 반드시 원래 값으로 되돌린다.** [Player Selection Circle Colors](reference.md#game-2c7a)와 대열 연출용 [Units.dat - Seek Range](reference.md#eud-662db8)·[Weapons.dat - Maximum Range](reference.md#eud-657470)는 장면이 끝날 때 저장해 둔 초기값으로 복원한다.
- **싱글플레이 체험용 로컬 입력을 쓰므로 멀티플레이에서 그대로 쓰지 않는다.** 이 시연은 [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)로 매 프레임 로컬 [Mouse Button State](reference.md#eud-6cddc0)·[Mouse Coordinate Y](reference.md#eud-6cddc8)를 읽어 [Sprite](reference.md#cunit-0c)를 잠깐 바꿔 끼운다. 유닛의 [Sprite](reference.md#cunit-0c)는 모든 클라이언트가 공유하는 동기 칸이므로 멀티플레이에서는 로컬 분기 안에서 바꾸지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
