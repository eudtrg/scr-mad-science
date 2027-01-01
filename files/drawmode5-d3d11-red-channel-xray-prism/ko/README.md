# 파란 수정부터 먼저 녹는 은폐 전환 셰이더

## 영상 설명
두 무대에서 원판 불투명 출력과 그리기 방식 `5` 은폐 전환의 색상 분리 효과를 나란히 보여 준다. 화면 아래 글씨는 현재 장면과 파동·펄스 회차, 조작 키를 표시한다.

- **`[J]` 7단계 프리즘 파동(1막)**: 맨 왼쪽 열은 원판 방식 `0` 기준열(미네랄·파일런·아콘·다크 아콘)로 고정된다. 오른쪽 7개 열이 4프레임씩 어긋나며 32프레임 주기로 순환 재생성되어, 파란 미네랄과 아콘·파일런 수정이 먼저 반투명으로 녹는 동안 빨간 다크 아콘과 파일런 황금 테두리가 늦게까지 남는 계단식 파동을 만든다.
- **`[K]` 1:1 거울 대조(2막)**: 왼쪽 6기(파일런·미네랄·플릿 비콘·포지·아콘·다크 아콘)는 원판 방식 `0`으로 서 있고, 오른쪽 대칭 6기가 34프레임마다 방식 `5`로 동시에 전환하며 파란 구체·수정과 황금·진홍 골격의 대비를 바로 옆에서 보여 준다.
- **`[L]` 원판 복구(3막)**: 수정한 이미지 10칸을 모두 `0`으로 되돌려 1막 32기 전체를 평범한 불투명 색으로 띄운다.

## 개념
```
 그리기 방식 5 (VisionCloaking · 4게임 프레임마다 단계 1..8 진행 -> 29번째 갱신에 방식 6)
   ├─ 1차 패스: 스프라이트 전체를 반투명 바탕(50%)으로 출력
   └─ 2차 패스: 부분 불투명 출력 (Direct3D 11 · 실시간 조명 끔 기준)
                픽셀의 빨강(R) 채널 값을 단계 임계값과 비교
        │
        ├─ 빨강 성분 낮음 (파란 미네랄·아콘·파일런 수정·플릿 비콘 구체) ── 초반 단계에 먼저 반투명
        └─ 빨강 성분 높음 (진홍 다크 아콘·황금 장갑·건물 테두리)        ── 후반 단계까지 늦게 잔존
        │
        ▼ 29번째 갱신 (단계 8 도달)
   방식 6(반투명 은폐)으로 전환 완료 + 소속 유닛 Status Flags |= 0x300
```

### ① 방식 `5`의 2패스 전환과 빨강 성분 기준 색상 분리
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Images.dat - Drawing Function](reference.md#eud-669e28)을 `5`(`VisionCloaking`)로 두고 유닛을 생성하면, 이미지는 4게임 프레임마다 단계 `1`~`8`을 밟아 29번째 갱신에 반투명 은폐 방식 `6`으로 넘어간다.
- 전환 중간 단계에서 엔진은 반투명 바탕 패스와 부분 불투명 패스를 겹쳐 그린다.
- **Direct3D 11에서 실시간 조명(Real-Time Lighting)을 끈 경우**, 부분 불투명 셰이더가 픽셀의 빨강(R) 성분을 기준으로 단계 임계값과 비교한다.
- 그 결과 빨강 성분이 낮은 파란 결정과 푸른 에너지([Mineral Field (Type 1)](reference.md#dat-units-176)·[Mineral Field Type1](reference.md#dat-images-347), [Protoss Archon](reference.md#dat-units-68)·[Archon Energy](reference.md#dat-images-134)~[Archon Swirl](reference.md#dat-images-136), [Protoss Pylon](reference.md#dat-units-156)·[Pylon](reference.md#dat-images-189)의 수정, [Protoss Fleet Beacon](reference.md#dat-units-169)·[Fleet Beacon](reference.md#dat-images-208)의 구체, [Protoss Forge](reference.md#dat-units-166)·[Forge](reference.md#dat-images-167)의 푸른 통풍구)가 초반 단계에 먼저 반투명해진다.
- 반대로 빨강 성분이 높은 진홍색 [Protoss Dark Archon](reference.md#dat-units-63)([Dark Archon Energy](reference.md#dat-images-925)~[Dark Archon Swirl](reference.md#dat-images-927))과 프로토스 건물의 황금 장갑·테두리는 더 뒤 단계까지 불투명 부분이 남아 X선 단면 같은 대비를 보여 준다.

### ② 생성 구간 감싸기와 7열 순환 파동
엔진은 유닛 이미지가 만들어지는 순간 표의 그리기 방식을 복사한다. 따라서 `beginPatchedSpawn()`으로 10개 이미지를 방식 `5`로 켠 뒤 전환 열만 생성하고 곧바로 `endPatchedSpawn()`으로 `0`에 되돌리면, 같은 종류의 원판 방식 `0` 기준열과 방식 `5` 전환열을 한 화면에 나란히 세울 수 있다.
- 1막에서는 왼쪽 기준열의 아콘·다크 아콘 초기 덧그림이 방식 `0`으로 끝나는 20틱 이후부터 방식 `5`를 켜 둔 채 1~7열을 4프레임 간격(`age 2..26`부터 32프레임 주기)으로 순환 재생성한다.
- 단계 `8` 완료 시 방식 `5`도 방식 `2`와 마찬가지로 소속 유닛에 은폐 비트(`0x300`)를 켜므로, 중립 미네랄이 사라지지 않도록 P1의 [Visibility Status](reference.md#cunit-e4) 비트(`| 1`)를 세워 반투명 유리로 유지한다.

```eps
// 10개 대상 이미지: 미네랄(347), 아콘(134..136), 다크 아콘(925..927), 파일런(189), 플릿 비콘(208), 포지(167)
function beginPatchedSpawn() {
    saveStock();
    for (var i = 0; i < IMG_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + XRAY_IMGS[i], DRAW_VISION_CLOAKING); // 방식 5
    }
}

function endPatchedSpawn() {
    for (var i = 0; i < IMG_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + XRAY_IMGS[i], savedDrawModes[i]);    // 원판 0 복원
    }
}
```

## 주의 사항
- **색상 분리 대비는 Direct3D 11 · 실시간 조명 끔 환경의 특성이다.** 실시간 조명을 켠 HD나 OpenGL 환경에서는 같은 빨강 채널 기준 분리가 나타나지 않는다.
- **전환이 끝나면 빨강·황금 부분도 함께 반투명 방식 `6`으로 넘어간다.** 색상 분리는 29번째 갱신 전까지의 전환 중간 단계에서 나타나는 상대적 속도 차이다.
- **방식 `5`는 완료 시 실제 은폐 상태(`0x300`)를 건다.** 게임플레이 판정이 바뀌는 동기 상태이므로 모든 플레이어가 같은 프레임에 적용하고, 시연의 `[J]`·`[K]`·`[L]` 전환도 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **제어된 유닛 생성 경로에만 적용한다.** 독립 효과나 안개 잔상 복제가 겹치지 않는 구간에서 10개 이미지를 쓰고 `[L]` 초기화 시 모두 `0`으로 복구한다.
