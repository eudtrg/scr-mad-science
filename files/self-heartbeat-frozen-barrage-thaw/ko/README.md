# 허공에 얼린 유도탄 88발의 두 채널 해동 사격

## 영상 설명
눈밭 두 갈래 길에 아군 무적 드라군 8기씩 두고, 각 줄 맞은편에 왕복 행군하는 적 부대(울트라리스크 3기·히드라리스크 5기)를 배치한다. 하단 HUD는 허공에 떠 있는 좌우 탄 수와 해동 상태를 보여 준다.

- **초기 장전 (88발 정지)**: 왼쪽 줄에 40발(`5×8` 격자, 채널 B), 오른쪽 줄에 48발(`6×8` 격자, 채널 A)의 실제 호밍 구체를 허공에 세운다. 출발 신호가 오기 전까지 88발 모두 제자리에 떠 있고 수명도 줄지 않는다.
- `[J]` **오른쪽 48발 해동**: 채널 A만 열자 왼쪽 40발 벽은 그대로 얼어 있는 사이 오른쪽 48발만 움직이는 적 부대를 추적해 섬멸한다.
- `[K]` **오른쪽 48발 아치 재장전**: 오른쪽 적 부대를 다시 세우고 새 구체 48발을 6줄 반원 아치로 쌓아 동시 88발(좌 40 + 우 48)을 다시 채운다.
- `[L]` **양쪽 88발 일괄 해동 및 초기화**: 채널 A와 B를 함께 열자 왼쪽 벽과 오른쪽 아치가 한꺼번에 풀려 양쪽 부대를 모두 쓰러뜨리고, 사용 탄 수가 `0`이 된 뒤 전역 표를 원복하고 재시작한다.

## 개념
```
 ① 허공 정지        ── 구체 이미지(547)에 출발 신호가 없는 스크립트(68) 부여
        │              state 0 대기: 이동·수명 카운트다운이 모두 멈춘다
        ▼
 ② 2채널 자가 박동  ── 본체 스크립트가 보이지 않는 씨앗 덧그림(224) 추가
        │              ├─ 채널 A (오른쪽): 스크립트 2  → 2틱마다 덧그림 59 자가 복제
        │              └─ 채널 B (왼쪽)  : 스크립트 17 → 2틱마다 덧그림 58 자가 복제
        ▼
 ③ 채널별 해동      ── 59 또는 58의 Iscript ID를 미사일 스크립트(257)로 6틱 전환
        │              다음 박동에서 태어나는 덧그림이 자기 탄에 출발 신호 전송
        ▼
 ④ 호밍 추격·반납   ── 호밍 비행 시작 → 150 스플래시 타격 → 탄 슬롯 0으로 반납
```

### ① 허공 정지와 고도 배치 — 출발 신호가 올 때까지 수명도 멈춘다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

드라군 무기(`66`)의 [Weapons.dat - Behavior](reference.md#eud-656670)를 `1`(표적 추적), [Weapons.dat - Effect](reference.md#eud-6566f8)를 `3`(아군 제외 스플래시), [Weapons.dat - Remove After](reference.md#eud-657040)를 `255`, [Weapons.dat - Damage Amount](reference.md#eud-656eb0)를 `150`으로 바꾸고 [Weapons.dat - Graphics](reference.md#eud-656ca8)에 에너지 구체 flingy(`173`)·스프라이트(`510`)·이미지(`547`)를 연결한다.
- 구체 이미지(`547`)의 [Images.dat - Iscript ID](reference.md#eud-66ec48)에 출발 신호가 없는 스크립트(`68`)를 넣으면, 탄은 [state](reference.md#cbullet-4d) `0`에서 대기하며 이동 물리([Flingy.dat - Top Speed](reference.md#eud-6c9ef8)·[Flingy.dat - Acceleration](reference.md#eud-6c9c78)·[Flingy.dat - Turn Radius](reference.md#eud-6c9e20)·[Flingy.dat - Movement Control](reference.md#eud-6c9858))와 수명 감소가 모두 멈춘다.
- 드라군을 대칭 짝으로 묶어 공격 시작 프레임([Movement Flags](reference.md#cunit-20) `0x08`, [Ground Weapon Cooldown](reference.md#cunit-55), [Order Queue Timer](reference.md#cunit-85))마다 [Weapons.dat - Graphics Y Offset](reference.md#eud-656c20)을 행별로 달리 써 주면 격자 벽과 반원 아치 높이가 정확히 쌓인다.

### ② 2채널 자가 박동 — 보이지 않는 덧그림이 2틱마다 다음 덧그림을 낳는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

본체 스크립트(`68`)는 생성 직후 그림자 덧그림(`224`)을 붙인다. `224`와 두 박동 이미지(`59`, `58`)의 [Images.dat - Drawing Function](reference.md#eud-669e28)을 모두 `3`(왜곡 0 은폐)으로 두어 화면에서 감춘다.
- 발사 직전 `arm(CH_A)`은 `224`의 [Images.dat - Iscript ID](reference.md#eud-66ec48)에 스크립트 `2`(`wait 2`, 이미지 `59` 추가, `end`), `arm(CH_B)`은 스크립트 `17`(`wait 2`, 이미지 `58` 추가, `end`)을 쓴다.
- 이미지 `59`는 `2`, `58`은 `17`을 실행하므로 대기 중인 탄마다 자기 채널의 박동 이미지를 2틱마다 새로 이어 붙인다.

```eps
// 발사 전 채널 지정 (덧그림 224의 스크립트로 채널 A=59 / 채널 B=58 분기)
function arm(channel) {
    if (channel == CH_A) dwwrite(I_SCRIPT + IMAGE_SEED * 4, CHAIN_A);
    else                 dwwrite(I_SCRIPT + IMAGE_SEED * 4, CHAIN_B);
}
// 채널 해동: 박동 이미지(59 또는 58)의 Iscript ID를 미사일 스크립트(257)로 6틱 전환
function wake(channels) {
    if ((channels & CH_A) != 0) { dwwrite(I_SCRIPT + BEAT_A * 4, SCRIPT_MISSILE); leftA = 6; }
    if ((channels & CH_B) != 0) { dwwrite(I_SCRIPT + BEAT_B * 4, SCRIPT_MISSILE); leftB = 6; }
}
// 매 프레임 호출: 6틱 뒤 자동으로 닫아 다음 탄이 다시 정지하게 한다
function step() {
    if (leftA > 0) { leftA -= 1; if (leftA == 0) dwwrite(I_SCRIPT + BEAT_A * 4, CHAIN_A); }
    if (leftB > 0) { leftB -= 1; if (leftB == 0) dwwrite(I_SCRIPT + BEAT_B * 4, CHAIN_B); }
}
```

### ③ 채널별 해동과 탄 슬롯 반납
`wake(CH_A)`로 이미지 `59`의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `257`로 바꾸면, 2틱 안에 오른쪽 구체마다 새로 태어나는 자식이 `257`을 실행해 자기 탄에 출발 신호를 보낸다.
- 채널 B(`58`)는 스크립트 `17` 그대로라 왼쪽 40발은 허공에 남는다. 양쪽을 함께 열 때(`wake(CH_A + CH_B)`)는 `59`와 `58` 두 칸을 함께 바꾸며, 모든 타격이 끝나면 [Bullet Pool In-Use Count](reference.md#eud-64debc)가 `0`으로 돌아온다.

```eps
// 허공의 탄이 0발일 때만 백업한 27개 DAT 항목을 원래 값으로 일괄 복원한다
function restoreAll() {
    if (savedCount == 0) return;
    visitAll(M_RESTORE);
    leftA = 0; leftB = 0;
}
```

## 주의 사항
- **전역 표는 허공의 탄이 0발일 때만 원복한다.** 무기·flingy([Flingy.dat - Sprite](reference.md#eud-6ca318))·스프라이트([Sprites.dat - Image](reference.md#eud-666160)·[Sprites.dat - Visible](reference.md#eud-665c48))·이미지 27개 항목을 바꾸므로 [Bullet Pool In-Use Count](reference.md#eud-64debc)가 `0`이 된 뒤 복원한다.
- **전역 탄 슬롯 상한(100발)을 넘기지 않는다.** 동시 최대 88발(한 주기 누적 136발)로 여유를 남겨 다른 무기 탄 생성 실패를 피한다.
- **채널 하나를 열면 그 채널의 대기 탄이 풀린다.** 단일 칸 전역 방송이 아니라 각 탄의 다음 박동 자식이 자기 채널의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 읽는 구조이므로, 양쪽을 모두 열 때는 두 칸을 함께 바꾼다.
- **무기 66 표를 쓰는 모든 드라군이 같은 설정을 공유한다.** [Weapons.dat - Cooldown](reference.md#eud-656fb8)과 [Weapons.dat - Graphics Y Offset](reference.md#eud-656c20) 등은 무기 66 전체에 걸린다.
- **시연의 `[J]`·`[K]`·`[L]` 입력은 로컬 키를 읽는다.** 혼자 보는 시연용으로 [Virtual Key Array](reference.md#eud-596a18)를 읽으므로, 멀티플레이에서는 모든 플레이어가 같은 프레임에 `wake`와 장전을 호출하도록 동기 명령으로 연결한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
