# 다섯 겹 번개 감옥을 여는 숨은 아콘 그림

## 영상 설명
어두운 실내 바닥에서 파란 P1 아콘·다크 아콘과 빨간 P2 적 분대를 대조한다. 화면 아래 글씨는 현재 장면, 마엘스트롬 시전과 피드백 처치 합계(`Cages`), 조작 키를 보여 준다.

- **`[J]` 좌우 대조(1막)**: 왼쪽 원판 아콘 2기는 재생성되는 적 질럿을 평범한 단층 충격파로 공격한다. 오른쪽 다크 아콘 2기는 적 9기 분대(하이 템플러 2기 포함)에 마엘스트롬과 피드백을 써, 상태이상에 걸린 분대 위로 다섯 겹 번개가 터지는 모습을 바로 옆에서 대조한다.
- **`[K]` 삼중 폭풍(2막)**: 아래쪽 다크 아콘 3기가 세 적 분대(각 하이 템플러 1기 + 주변 6기, 총 21기)에 마엘스트롬과 피드백을 연속으로 쏟아 전장을 번개 폭풍으로 채운다.
- **`[L]` 원판 초기화**: 수정한 스프라이트 표 4칸을 원래 값으로 되돌리고 1막 배치를 다시 세운다.

## 개념
```
 같은 GRP 파일(thingy\emsHit.grp)의 두 가지 이미지 항목
   이미지 548 (스크립트 268) ── 원판 아콘 공격용 · domissiledmg 포함 · 단층 충격파
   이미지 547 (스크립트 316) ── 스프라이트 기본 배정 없음 · 피해 명령 없음
        │                       특수 오버레이(archon.lob)로 4개 번개 아크 추가
        ▼
 ① 스프라이트 교체 ── 마엘스트롬(514, 2B)과 피드백(500~502, 6B) 총 8B만 547로 변경
        │             원판 아콘 공격 스프라이트(366 -> 548)는 그대로 둔다
        ▼
 ② 다섯 겹 연출    ── 부모 547이 첫 프레임과 wait 1을 지난 뒤
        │             4개 자식 번개(550~553)를 연달아 붙여 5겹 번개로 터진다
```

### ① 547번 이미지 — 같은 타격 그림에 숨어 있는 5겹 번개 스크립트
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

원판 아콘의 일반 공격은 [Psionic Shockwave (Normal)](reference.md#dat-weapons-70) → [Psionic Shockwave Hit](reference.md#dat-sprites-366) → [Psionic Shockwave Hit](reference.md#dat-images-548)(스크립트 `268`)을 쓴다. 바로 앞 번호인 [Archon Birth (Unused)](reference.md#dat-images-547)은 같은 `thingy\emsHit.grp`를 쓰지만 어느 원판 스프라이트에도 배정되지 않은 별도 항목이다.
- 이미지 `547`에는 스크립트 `316`과 4칸짜리 [Images.dat - Special Overlay](reference.md#eud-667b00)(`protoss\archon.lob`)가 연결돼 있다.
- 스크립트 `316`의 `Init`은 중앙 충격파(`playfram 0`)를 띄우고 `wait 1`을 지난 뒤 `imguluselo` 2개와 `imgoluselo` 2개를 대기 없이 연달아 실행한다.
- 이 네 자식은 [Psionic Storm Part1](reference.md#dat-images-550)·[Psionic Storm Part2](reference.md#dat-images-551)(스크립트 `317`)과 좌우 반전이 포함된 [Psionic Storm Part3](reference.md#dat-images-552)·[Psionic Storm Part4](reference.md#dat-images-553)(스크립트 `318`)로, 세 GRP 파일(`emsHit.grp`, `elect02a.grp`, `elect02.grp`)을 써 한 스프라이트 안에 다섯 이미지를 겹쳐 띄운 뒤 모두 `end`로 깨끗이 끝난다.

### ② 아콘 대신 다크 아콘 기술에 연결하는 이유
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

이미지 `548`의 스크립트 `268`은 `sigorder 1`과 `domissiledmg`를 실행해 아콘의 공격 피해를 처리한다. 반면 이미지 `547`의 스크립트 `316`에는 피해 실행 명령이 없다. 그래서 아콘 공격 스프라이트 `366`을 `547`로 바꾸면 공격 피해가 들어가지 않는다.
- 대신 피해·기절 판정이 엔진 주문 루틴 안에서 따로 끝난 뒤 순수 시각 효과만 띄우는 [Protoss Dark Archon](reference.md#dat-units-63)의 기술 스프라이트에 `547`을 연결한다.
- [Sprites.dat - Image](reference.md#eud-666160)에서 마엘스트롬 효과([Maelstrom Hit](reference.md#dat-sprites-514), 원래 [Maelstrom Hit](reference.md#dat-images-998))만 바꾸면 2바이트, 피드백 처치 효과 3종([Feedback Hit (Small)](reference.md#dat-sprites-500)·[Feedback Hit (Medium)](reference.md#dat-sprites-501)·[Feedback Hit (Large)](reference.md#dat-sprites-502), 원래 [Feedback (Small)](reference.md#dat-images-979)~[Feedback Hit (Large)](reference.md#dat-images-981))까지 함께 바꾸면 총 8바이트다.
- 마엘스트롬의 기절 판정([Maelstrom Timer](reference.md#cunit-124))과 피드백의 마나 비례 피해는 원래 주문 로직이 그대로 처리하므로, 왼쪽 원판 아콘(`366 → 548`)의 공격을 깨뜨리지 않고 다크 아콘 주문에만 다섯 겹 번개를 씌울 수 있다.

```eps
function writeSpriteImageSafe(sprId, imgId) {
    if (sprId < 517 && imgId < 999) {
        wwrite(SPRITE_IMAGE_TBL + sprId * 2, imgId);
    }
}

function enableBetaArchonCage() {
    if (!saved) init();
    writeSpriteImageSafe(SPR_MAELSTROM,  IMG_BETA_CAGE); // 514 -> 547 (2B)
    writeSpriteImageSafe(SPR_FEEDBACK_S, IMG_BETA_CAGE); // 500 -> 547
    writeSpriteImageSafe(SPR_FEEDBACK_M, IMG_BETA_CAGE); // 501 -> 547
    writeSpriteImageSafe(SPR_FEEDBACK_L, IMG_BETA_CAGE); // 502 -> 547 (총 8B)
}
```

## 주의 사항
- **피해 명령이 필요한 무기 스프라이트에는 `547`을 연결하지 않는다.** 스크립트 `316`에는 `domissiledmg`가 없으므로, 판정이 이미 끝난 뒤 뜨는 주문·폭발·장식 효과 스프라이트에 연결한다.
- **`Sprites.dat - Image` 쓰기는 `999` 미만만 허용한다.** 쓰기 시 같은 4바이트 쌍의 두 이미지 번호가 모두 `999` 미만인지 검사하므로 `547`과 이웃 값이 모두 범위를 만족하는지 확인한다.
- **이미지 한 번에 5칸을 쓴다.** 부모 `547`과 자식 4장이 한 스프라이트의 이미지 풀에서 할당되므로, 화면에 효과가 몰릴 때 이미지 풀 여유가 부족하면 일부 자식이 생략될 수 있다.
- **전역 스프라이트 표를 바꾸므로 모든 플레이어가 동기로 적용한다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 동맹 패킷으로 동기화하며, `[L]` 초기화 시 네 칸을 원래 값(`998`, `979`~`981`)으로 되돌린다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
