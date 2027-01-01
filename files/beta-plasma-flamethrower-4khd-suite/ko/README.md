# 벙커에서 깨우는 녹색 플라즈마 화염 삼종

## 영상 설명
어두운 실내 바닥 왼쪽에는 야외 원판 분대(파이어뱃 3기 + 마린 2기)가 동쪽을 향해 주황 불꽃과 총탄을 쏘고, 오른쪽에는 파이어뱃 3기와 짐 레이너 마린 1기가 탄 벙커가 서 있다. 화면 아래 글씨는 현재 막, 누적 격파 수와 조작 키를 보여 준다.

- **1막(좌우 대비)**: 왼쪽 야외 분대는 주황 화염으로, 오른쪽 벙커는 서쪽과 동쪽의 벌처 표적을 향해 녹색 플라즈마 화염과 액체 방울·녹색 착탄 폭발을 번갈아 쏘며 색을 대조한다.
- **2막(360도 회전 사격)**: 벙커 주변 8방위(북·북동 → 동·남동 → 남·남서 → 서·북서)에 벌처 표적이 2기씩 시계 방향으로 등장해 16방향 플라즈마 화염과 액체 방울이 사방으로 뻗어 나간다.
- **3막(`[K]` 하차 복귀)**: 남쪽 표적 줄에 벙커가 녹색 플라즈마를 쏘다가 벙커를 비우면, 같은 파이어뱃 3기가 밖으로 나와 다음 사격부터 즉시 원판 주황 화염으로 같은 표적을 불태운다.
- **`[J]`/`[L]`**: `[J]`는 자동 시연을 다시 재생하고, `[L]`은 수정한 DAT 3칸을 모두 원판 값으로 되돌린다.

## 개념
```
 단 한 번의 8바이트 DAT 연결 (매 프레임 트리거 불필요)
   ① sprites.dat 378 (2B) ── 421(주황 화염) -> 419(녹색 플라즈마 화염, 136프레임)
   ② sprites.dat 377 (2B) ── 306(벙커 총구) -> 420(플라즈마 액체 방울, 68프레임)
   ③ weapons.dat   1 (4B) ── flingy 142 -> 164(스프라이트 354 -> 이미지 505 녹색 착탄)
        │
        ▼ 벙커 안: 파이어뱃 3기 + 짐 레이너(마린) 1기 탑승
   파이어뱃 벙커 사격 ── 스프라이트 378 -> 이미지 419 녹색 플라즈마 화염
   레이너 벙커 사격   ── 스프라이트 377 -> 이미지 420 액체 방울 + 무기 1 -> 이미지 505 착탄
        │
        ▼ 벙커 밖 하차
   야외 파이어뱃 사격 ── 자체 iscript가 이미지 421을 직접 불러 다음 사격부터 원판 주황 화염
```

### ① 8바이트로 연결하는 플라즈마 그래픽 3종
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

원판 데이터에는 기본 벙커 사격과 영웅 마린 무기에 연결되지 않은 플라즈마 계열 그래픽 3종이 그대로 들어 있다. [Sprites.dat - Image](reference.md#eud-666160) 두 칸과 [Weapons.dat - Graphics](reference.md#eud-656ca8) 한 칸을 바꿔 세 효과를 한 번에 깨운다.
- **플라즈마 화염 (2B)**: 벙커 파이어뱃 사격 스프라이트([FlameThrower](reference.md#dat-sprites-378), 원래 [FlameThrower](reference.md#dat-images-421))를 [Acid Spray (Unused)](reference.md#dat-images-419)로 바꾼다. 이미지 `419`는 136프레임(17방향×8묶음, 그리기 방식 `9`, 리맵 `2`)으로 사방으로 뻗는 녹색 플라즈마 불줄기를 그린다.
- **플라즈마 액체 방울 (2B)**: 벙커 마린 총구 스프라이트([Bunker Overlay](reference.md#dat-sprites-377), 원래 [Bunker Overlay](reference.md#dat-images-306))를 [Plasma Drip (Unused)](reference.md#dat-images-420)으로 바꾼다. 이미지 `420`은 68프레임(17방향×4묶음)짜리 방향성 액체 방울 효과다.
- **플라즈마 착탄 폭발 (4B)**: [Jim Raynor (Marine)](reference.md#dat-units-20)의 [Gauss Rifle (Jim Raynor-Marine)](reference.md#dat-weapons-1) 그래픽을 [Gauss Rifle Hit](reference.md#dat-flingy-142)에서 [Plasma Drip Hit (Unused)](reference.md#dat-flingy-164)로 바꾼다. 이 flingy는 [Plasma Drip Hit (Unused)](reference.md#dat-sprites-354) → [Plasma Drip Hit (Unused)](reference.md#dat-images-505)로 이어져 착탄 자리에 녹색 폭발을 띄운다.

```eps
function applyPlasmaSuite() {
    if (!saved) init();
    if (IMG_PLASMA_DRIP < 999) {
        wwrite(SPRITE_IMAGE_TBL + SPR_BUNKER_MARINE * 2, IMG_PLASMA_DRIP);   // 377 -> 420
    }
    if (IMG_PLASMA_FLAME < 999) {
        wwrite(SPRITE_IMAGE_TBL + SPR_BUNKER_FIREBAT * 2, IMG_PLASMA_FLAME); // 378 -> 419
    }
    dwwrite(WEAPON_FLINGY_TBL + WPN_PLASMA_MARINE * 4, FLINGY_PLASMA_HIT);   // 무기 1 -> flingy 164
}
```

### ② 벙커 탑승 구성과 하차 시 주황 불꽃 복귀 원리
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

세 효과가 한꺼번에 나오려면 벙커에 파이어뱃만 태워서는 안 되고 **파이어뱃과 짐 레이너(마린)를 함께 태워야 한다**.
- [Terran Firebat](reference.md#dat-units-32)은 [Flame Thrower (Normal)](reference.md#dat-weapons-25)을 쏠 때 벙커 안에서 스프라이트 `378`(플라즈마 화염)을 생성한다.
- [Jim Raynor (Marine)](reference.md#dat-units-20)은 벙커 안에서 스프라이트 `377`(액체 방울)을 생성하고, 무기 `1`이 flingy `164`(녹색 착탄 `505`)를 띄운다.
- 오더 111([Unload Unit (Transport)](reference.md#dat-orders-111))로 파이어뱃을 벙커 밖으로 내리면, 야외 파이어뱃은 스프라이트 `378`을 거치지 않고 자체 공격 스크립트(`imgol 421`)로 주황 불꽃 이미지 `421`을 직접 호출한다. 그래서 DAT 3칸을 그대로 둔 채로도 하차한 파이어뱃의 다음 지상 공격부터 즉시 원래 주황 불꽃이 나온다.

## 주의 사항
- **파이어뱃만 벙커에 태우면 화염만 나오고 방울과 착탄은 나오지 않는다.** 액체 방울(`377`)과 착탄(`무기 1`)은 함께 태운 짐 레이너(마린)의 사격에서 나온다.
- **세 DAT 칸은 맵 전체에서 공유한다.** 다른 벙커 안의 모든 파이어뱃·마린과 야외 짐 레이너(마린)도 같은 효과를 공유하므로, 시연처럼 초기화(`[L]`) 시 원래 값(`306`, `421`, `142`)으로 되돌린다.
- **`Sprites.dat - Image` 쓰기는 `999` 미만만 허용한다.** `419`·`420`과 이웃 항목이 모두 `999` 미만인지 확인하고 쓴다.
- **멀티플레이에서는 패치와 복구를 동기로 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 키 요청은 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
