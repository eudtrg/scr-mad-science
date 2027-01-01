# 공중 함선 먼지표로 찍는 좌우 거울 성단

## 영상 설명
어두운 황혼 지형에서 원판 건물 착륙 먼지와 공중 함선의 거울 성단·관문 생성을 두 막으로 보여 준다. 화면 아래 글씨는 생성한 성단·관문 수, 늘어난 유닛 수, 관문을 통과한 분대 수와 조작 키를 표시한다.

- **`[J]` 원판 배럭 vs 9칸 거울 성단(1막)**: 왼쪽 원판 배럭은 이륙했다 착륙하며 평범한 회색 먼지만 잠깐 뿜고 사라진다. 오른쪽 사이언스 베슬은 168픽셀 떨어진 두 지점에서 착륙 먼지(`.lou`, 슬롯 `0`~`4`)와 이륙 먼지(`.lod`, 슬롯 `5`~`8`)를 1틱씩 불러, 깃발·사이오닉 에미터·터렛·포지 아치 등 10개의 좌우 반전 스프라이트 성단을 추가 유닛 `0`기로 찍어 낸 뒤 위쪽으로 빠진다.
- **`[K]` 발키리 거울 회랑(2막)**: 발키리가 네 경유점을 따라 곡선으로 날며 매 지점마다 터렛·번데기·컴샛·깃발 쌍둥이 관문 4쌍(8스프라이트)을 찍어 내고, 이어서 벌처 5기가 5열로 네 관문을 모두 통과한다(`Squad Passed: 5/5`).
- **`[L]` 초기화**: 오프스크린 파일런 보조 링크로 찍어 둔 독립 스프라이트를 모두 회수하고, 수정한 모든 표를 원판으로 복구한다.

## 개념
```
 공중 함선의 기존 25칸 먼지 좌표표 (.lou / .lod)
   1차 구간 (슬롯  0..8)  ── 먼지 스프라이트 323..331을 기본 방향(flip=0)으로 생성
   2차 구간 (슬롯 16..24) ── 먼지 스프라이트 323..331을 강제 좌우 반전(flip=1)으로 생성
        │
 ① 먼지 그림 교체  ── 1틱 동안 323..331의 이미지·그리기 방식·고정 스크립트(289)만 교체
        ▼
 ② 1틱 오더 펄스   ── 착륙(오더 71 단계 3)으로 .lou, 이륙(오더 74 단계 2)으로 .lod 호출
        │             착륙 펄스 중 건물 배치 크기를 0으로 두어 바닥 점유 방지
        ▼
 ③ 즉시 복구       ── 다음 틱에 DAT 원복 + 오더 74 단계 3(그림자)·오더 150(고도·충돌) 복구
```

### ① 공중 함선의 기존 `.lou`/`.lod` 표와 강제 좌우 반전
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [현재 오더](concepts/current-order.md)

[Terran Science Vessel](reference.md#dat-units-9)(이미지 [Science Vessel (Base)](reference.md#dat-images-260))과 [Terran Valkyrie](reference.md#dat-units-58)(이미지 [Valkyrie](reference.md#dat-images-939))에는 각각 25칸짜리 [Images.dat - Landing Dust Overlay](reference.md#eud-666778)(`.lou`, [Images Landing Dust Overlay Array](reference.md#eud-52217c))와 이륙 먼지표(`.lod`, [Images Liftoff Dust Overlay Array](reference.md#eud-523118))가 그대로 남아 있다.
- 엔진의 먼지 생성기는 먼지 좌표표 자체를 바꾸지 않아도 호출된다. 첫 구간(슬롯 `0`~`8`)은 기본 방향으로, 두 번째 구간(슬롯 `16`~`24`)은 강제 좌우 반전(`flip = 1`)을 지정해 독립 스프라이트 [Building Landing Dust Type1](reference.md#dat-sprites-323)~[Building Lifting Dust Type4](reference.md#dat-sprites-331)를 생성한다.
- 이 두 번째 구간의 강제 반전은 회전 플래그(`Graphics Turns`)가 `0`인 1방향 그림에도 적용된다. 시연이 쓰는 [Flag](reference.md#dat-images-392)·[Psi Emitter](reference.md#dat-images-394)·[Missile Turret (Base)](reference.md#dat-images-296)·[Forge Overlay](reference.md#dat-images-168)·[Mature Chrysalis](reference.md#dat-images-78)·[Comsat Station](reference.md#dat-images-271) 여섯 그림 모두 회전이 `0`이지만 좌우가 뒤집힌 쌍으로 찍힌다.
- 먼지 생성 직전 1틱 동안만 [Sprites.dat - Image](reference.md#eud-666160)(`323`~`331`), 대상 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)(방식 `0`·`13`·`14`·`16`), [Images.dat - Iscript ID](reference.md#eud-66ec48)(`289`: `wait 125; goto` 정지 유지)을 바꾸고 다음 틱에 곧바로 원복한다.

### ② 1틱 오더 펄스와 함선 상태·타일 보호
착륙과 이륙 먼지 생성기는 각각 오더 71([Land (Building)](reference.md#dat-orders-71))의 단계 `3`과 오더 74([Is Lifting Off](reference.md#dat-orders-74))의 단계 `2`에서 실행된다.
- 공중 함선 생성 순간에만 함선 이미지(`260`~`262`, `939`~`940`)의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)을 `0`으로 두어 이륙 애니메이션 호출을 안전하게 건너뛴다.
- 착륙(`.lou`) 펄스 1틱 동안에는 [Units.dat - Building Dimensions](reference.md#eud-662860)을 `0`으로 비워 땅에 건물 점유 비트가 찍히지 않게 막고, [Status Flags](reference.md#cunit-dc)의 착륙 건물 비트(`0x02`)를 끈 채 [Main Order State](reference.md#cunit-4e) `3`과 [Order Signal](reference.md#cunit-4f) `0x10`을 넣고 오더 71을 건다.
- 펄스 다음 틱에 모든 DAT 표를 원판으로 되돌린 뒤, 착륙 펄스 뒤에는 오더 74 단계 `3`으로 그림자 높이를 맞추고 오더 150([Reset Collision (2 Units)](reference.md#dat-orders-150))으로 원래 공중 고도와 이동 상태를 복구한다.

```eps
function armLandLouPulse(u, uid) {
    if (uid == UID_VESSEL || uid == UID_VALKYRIE) {
        dwwrite(UNIT_PLACE_TBL + uid * 4, 0);          // 배치 크기 0: 타일 점유 방지
    }
    var ux = wread(u + 0x28); var uy = wread(u + 0x2A);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFFFFD);  // GroundedBuilding(0x02) 해제
    bwrite(u + 0x20, bread(u + 0x20) & 0xBC);          // 이동 정지
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);
    bwrite(u + 0x4E, 3);                               // 단계 3: .lou 먼지 생성기
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10);
    bwrite(u + 0x4D, ORD_LAND);                        // Land (Building) (71)
}
```

### ③ 정지 독립 스프라이트 회수
스크립트 `289`로 고정된 성단·관문은 독립 스프라이트라 성단을 찍는 순간에는 유닛 수가 늘지 않는다. 장면을 바꾸거나 초기화할 때는 `323`~`331`에서 새로 잡힌 스프라이트 주소를 화면 밖 임시 파일런의 보조 스프라이트 칸(`+0xD0`)에 연결한 뒤 `RemoveUnit`으로 파일런을 지워 스프라이트 풀로 회수한다.

## 주의 사항
- **먼지 스프라이트 `323`~`331`은 모든 테란 건물이 같이 쓴다.** 펄스 다음 틱에 반드시 원판 값으로 되돌려야 왼쪽 배럭 같은 일반 테란 건물 착륙 먼지가 오염되지 않는다.
- **오더 타이머 재조정으로 오더 74가 1틱 미뤄질 수 있다.** 다음 틱 시작 시 함선이 아직 오더 74 단계 `2`에 머물러 있으면 표 복구를 1틱 미뤄 펄스가 실행된 뒤 원복한다.
- **정지 독립 스프라이트는 많이 쌓으면 스프라이트 풀(2,500칸)을 차지한다.** 장면 전환이나 초기화 시 임시 파일런 회수 루틴으로 제때 비워 준다.
- **전역 DAT와 오더 펄스는 동기로 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 입력은 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
