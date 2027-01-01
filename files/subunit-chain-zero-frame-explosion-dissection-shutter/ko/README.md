# 폭발을 8단계로 얼린 해부도와 수동 1틱 셔터

## 영상 설명
배틀크루저 8기·캐리어 8기·이륙한 커맨드 센터 8기(3줄 × 8기 = 24기)를 격자로 세우고, 오른쪽 위 비교용 배틀크루저 1기가 먼저 평소 속도로 터진다. 더 오른쪽에는 수동 셔터용 이륙 커맨드 센터 1기를 둔다.

- `[J]` **3줄 8단계 폭발 동결**: 24기를 폭파한 다음 틱에 폭발 스프라이트를 분리하고, 2틱 동안 숨김 체인을 빌려 각 줄을 `+2`~`+16`틱(2틱 간격 8단계)으로 벌린 채 공중에 멈춘다. 이어 살아 있는 레이스 4기가 얼어붙은 폭발 사이를 날아간다.
- `[K]` **중앙 폭발 수동 1틱 셔터**: 카메라가 오른쪽 커맨드 센터를 폭파해 멈춘 뒤 `[K]`를 눌렀다 뗄 때마다 1틱씩 전진시켜, 첫 사망 틱 포함 28틱(수동 27회) 만에 소멸시킨다.
- `[L]` **24개 시간차 해동**: 3줄 해부도로 돌아와 `[L]`을 누르면 24개 폭발이 1배속으로 재개돼 오른쪽(`+16`틱)부터 왼쪽 순서로 도미노처럼 사라진다.

## 개념
```
 숨김 목록 순회 (드랍십 3척 × 탑승 시빌리안 8기 = 24기, 행마다 독립 체인)
   D[0] ──Sub Unit──▶ D[1] ──Sub Unit──▶ … ──Sub Unit──▶ D[7]
    (1회/틱)            (2회/틱)                           (8회/틱)  → 행당 36회, 3줄 합 108회
        │
 ① 분리·노출 (2틱) ── 폭파 다음 틱 사망 유닛의 Sprite를 0으로 떼어 D[0..23]에 2틱 대여 (+2..+16틱)
 ② 동결·주차       ── Sub Unit 체인을 모두 끊고 D[0..23]에 각자 원래 Sprite 복원 (레이스 4기 통과)
 ③ 1틱 수동 셔터   ── 체인이 끊긴 첫 더미 D[0]에 중앙 폭발을 1틱만 빌려주고 바로 주차 (27회)
 ④ 시간차 해동     ── 체인 없이 D[0..23]에 24개 폭발 재연결 → 오른쪽부터 1배속 소멸
```

### ① 수송선 숨김 체인 — 행마다 8기를 이어 1~8배속을 만든다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

화면 밖 무적 드랍십 3척에 시빌리안 8기씩 총 24기(`D[0..23]`)를 태우면, 승객들은 [Hidden Unit List Head](reference.md#eud-628428)가 가리키는 숨김 목록에 들어간다.
- 숨김 목록 갱신은 각 승객의 스프라이트를 전진하면서 [Sub Unit](reference.md#cunit-70)이 가리키는 유닛도 재귀로 함께 갱신한다.
- 한 줄 8기를 `D[0] → D[1] → ... → D[7]`로 직렬 연결하면(행 경계는 잇지 않음) `k`번째 더미는 1틱에 `k + 1`회 스프라이트를 굴린다(행당 `36`회, 3줄 합 `108`회). 시빌리안 24기는 완성 탑승 상태([Status Flags](reference.md#cunit-dc) `0x41`, [Connected Unit](reference.md#cunit-80)이 드랍십)에서 [Main Order ID](reference.md#cunit-4d)·[Secondary Order ID](reference.md#cunit-a6)를 [Nothing 2 (Normal)](reference.md#dat-orders-23), [Movement State](reference.md#cunit-97)를 `2`로 둔다.

### ② 폭파 분리와 2틱 노출 — 8단계 해부도로 얼린다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

`[J]`로 24기에 `KillUnit`을 내리면 사망 처리가 1틱 진행되며 폭발 스프라이트가 열린다.
- 다음 틱(`start + 1`)에 사망 중인 각 유닛([Main Order ID](reference.md#cunit-4d) `0` [Die](reference.md#dat-orders-0), [Main Order State](reference.md#cunit-4e) `1`)의 [Sprite](reference.md#cunit-0c)를 `0`으로 비워 폭발 스프라이트를 떼어 낸다. 유닛 칸은 회수되지만([Unit Pool In-Use Count](reference.md#eud-6283f0) 감소) 폭발 스프라이트는 화면에 남는다.
- 즉시 `links(1)`로 세 줄 체인을 켜고 `S[0..23]`을 `D[0..23]`의 [Sprite](reference.md#cunit-0c)에 2틱 대여한 뒤, `start + 3`에 `links(0)`으로 체인을 끊고 각 더미의 원래 스프라이트 `orig[i]`를 되돌린다(`park(i)`). 24개 폭발이 `+2`~`+16`틱으로 얼어 있는 동안 최고속([Flingy Top Speed](reference.md#cunit-34))·가속도([Flingy Acceleration](reference.md#cunit-48))를 높인 살아 있는 레이스 4기가 그 사이를 가로지른다.

```eps
function links(on) {
    for (var i = 0; i < 24; i++) {
        var next = 0;
        if (on && i % 8 < 7) next = D[i + 1];
        dwwrite(D[i] + 0x70, next);     // 행 경계를 넘지 않는 Sub Unit 체인
    }
}
function expose() {                     // 폭파 다음 틱 분리 후 2틱 대여
    for (var i = 0; i < 24; i++) { detach(U[i], S[i]); U[i] = 0; }
    links(1);
    for (var i = 0; i < 24; i++) dwwrite(D[i] + 0x0C, S[i]);
}
function freezeRows() {                 // 2틱 뒤 체인 해제 + 원래 더미 Sprite 복원
    links(0);
    for (var i = 0; i < 24; i++) park(i);
}
```

### ③ 1틱 수동 셔터와 오른쪽부터 사라지는 도미노 해동
체인을 끊은 상태에서는 더미 한 기가 스프라이트를 1틱에 정확히 1회만 전진시킨다.
- 오른쪽 커맨드 센터에서 분리한 `S[24]`는 꼬리가 아니라 체인이 끊긴 첫 더미 `D[0]`에 빌려준다. `[K]`를 누를 때마다 `step()`이 `D[0]`의 [Sprite](reference.md#cunit-0c)에 `S[24]`를 넣고 다음 틱 `closeShutter()`가 바로 `orig[0]`으로 주차해 28번째 틱(수동 27회)에 끝까지 소멸시킨다.
- `[L]`을 누르면 체인 없이 `S[0..23]`을 `D[0..23]`에 다시 연결해 1배속으로 굴린다. 배틀크루저·캐리어는 `17 - 2 × (i % 8)`틱, 커맨드 센터는 8틱 뒤에 오른쪽부터 사라지며, 24개가 모두 끝나면 `restore(24)`로 더미와 잔해 이미지를 원복한다.

```eps
function step() {                       // 중앙 폭발을 체인 끊긴 D[0]에 1틱만 대여
    if (busy || !S[24] || steps >= 27 || dwread(D[0] + 0x70)) { errors++; return; }
    dwwrite(D[0] + 0x0C, S[24]); busy = 1;
}
function closeShutter() {               // 다음 틱 즉시 orig[0]으로 주차
    if (!dwread(D[0] + 0x0C)) { S[24] = 0; returned = 1; }
    steps++; busy = 0; park(0);
}
```

## 주의 사항
- **살아 있는 더미의 스프라이트 칸을 `0`으로 둔 채 다음 틱으로 넘기지 않는다.** 대여를 끊은 같은 틱 안에 `park(i)`로 원래 [Sprite](reference.md#cunit-0c)(`orig[i]`)를 되돌려 놓는다.
- **보조 유닛 체인은 행 경계를 넘지 않고 순환을 만들지 않는다.** [Sub Unit](reference.md#cunit-70)이 앞선 더미나 자신을 다시 가리키면 숨김 목록 재귀가 무한 루프에 빠진다.
- **24기가 모두 탑승한 상태에서만 체인을 켠다.** [Move/Enter Transport](reference.md#dat-orders-92)로 드랍십에 탑승하고 [HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)가 정상인지 먼저 확인한다.
- **임시로 바꾼 전역 표는 사용 뒤 원복한다.** [Units.dat - Start Direction](reference.md#eud-6605f0)·레이스용 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)·[Flingy.dat - Acceleration](reference.md#eud-6c9c78)·잔해 스프라이트 `274`의 [Sprites.dat - Image](reference.md#eud-666160)(`542`)는 사용 직후나 해동 완료 시 되돌리며, 배치 간격용 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)도 실전 맵에서는 함께 복원한다.
- **시연 키 입력은 로컬 키를 읽는다.** `[J]`·`[K]`·`[L]` 입력은 싱글 체험용으로 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. [Sprite](reference.md#cunit-0c)·[Sub Unit](reference.md#cunit-70) 조작은 동기 상태이므로 멀티플레이에서는 모든 클라이언트가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
