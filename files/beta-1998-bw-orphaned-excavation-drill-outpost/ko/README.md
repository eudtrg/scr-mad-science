# 원판에 숨은 굴착기·감시탑 설원 전초기지

## 영상 설명
눈 덮인 전장의 두 구역(A구역 장식 전초기지, B구역 실전 테란 기지)을 카메라 전환으로 보여 준다. 화면 아래 글씨는 현재 구역, 채취한 가스량, 격퇴한 적 수, 파괴된 건물 수와 조작 키를 표시한다.

- **`[H]` 장식 전초기지(A구역)**: CHK `THG2`로 배치한 회전 굴착기 3대, 쌍첨 감시탑 2기, 경사 레이더 2기, 설원 소나무 4종 8그루, 대형 식물 2그루(8종 21개) 사이를 마린 6기와 파이어뱃 2기가 순찰한다.
- **`[J]` 실전 굴착 기지(B구역)**: 굴착기 정제소에서 SCV 3기가 가스를 캐 커맨드 센터로 나르며 상단 가스 수치가 실시간으로 오른다. 감시탑 터렛 2기가 대공 미사일을 쏘고 레이더 벙커 2기 앞 방어 분대(10기)가 두 차례 몰려오는 저글링 12기·뮤탈리스크 7기(총 19기)를 막아 낸다.
- **`[K]` 기지 폭파(B구역)**: 적 배틀크루저 2기가 굴착기 정제소에 야마토포를 쏘고, 적 시즈 탱크 4기가 두 대씩 짝을 이뤄 감시탑 터렛 2기와 레이더 벙커 2기를 포격해 5채를 모두 파괴한다.
- **`[L]` 초기화**: B구역을 비우고 수정한 DAT 12개 칸을 원판으로 복구한 뒤 A구역으로 돌아가 B구역을 다시 준비한다.

## 개념
```
 ① CHK 장식 소환  ── THG2 레코드에 0x1000 비트를 켜 8종 21개 미사용 스프라이트를
        │             EUD 쓰기 없이 맵 로드와 동시에 독립 스프라이트로 배치한다
        ▼
 ② 실전 건물 교체 ── 정제소(263)·터렛(259)·벙커(262)의 이미지를 756·795·779로 바꾸고
        │             Clickable=1을 켜 클릭과 선택을 살린다
        ▼
 ③ 파괴 스크립트  ── 원래 장식 스크립트(401·337)에는 Death 헤더가 없어 건물 파괴 시 문제가 생긴다
        │             회전(112)·대공(120)·폭발(116) 스크립트로 바꿔 채굴·사격·폭파를 완주한다
```

### ① CHK `THG2` 장식 소환 — 에디터에 없는 8종 스프라이트를 띄운다
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md)

CHK `THG2` 10바이트 레코드의 플래그에 `0x1000`을 켜면 엔진이 유닛 대신 독립 스프라이트로 곧바로 생성한다. 에디터 팔레트에 들어 있지 않지만 원판 스프라이트 표에 남아 있는 8종을 이 경로로 소환한다.
- 회전 굴착기: [Unknown Twilight](reference.md#dat-sprites-393) → [Unknown Twilight](reference.md#dat-images-756)(3프레임 회전).
- 쌍첨 감시탑: [Unknown416](reference.md#dat-sprites-416) → [Unknown795](reference.md#dat-images-795)(1프레임 + 그림자 `796`).
- 경사 레이더: [12/33 Ice](reference.md#dat-sprites-406) → [12/33 Ice1](reference.md#dat-images-779)(1프레임 + 그림자 `780`).
- 설원 소나무 4종(스프라이트 `410`~`413`, 이미지 `787`~`790`)과 대형 식물([Unknown Desert](reference.md#dat-sprites-452), 이미지 `862`).
- A구역의 21개 장식은 EUD 메모리 쓰기 없이 맵 파일만으로 로드된다.

### ② 실전 테란 기지 교체와 안전한 파괴 스크립트 연결
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

B구역은 실제 [Terran Refinery](reference.md#dat-units-110)·[Terran Missile Turret](reference.md#dat-units-124)·[Terran Bunker](reference.md#dat-units-125)의 [Sprites.dat - Image](reference.md#eud-666160)를 굴착기·감시탑·레이더 이미지로 갈아 끼워 실전 건물 기능을 그대로 쓴다.
- 원래 장식 이미지 `756`(스크립트 `401`), `779`·`795`(스크립트 `337`)는 `Init`만 선언돼 있고 `Death` 헤더가 비어 있다. 건물에 그대로 쓰면 파괴될 때 없는 동작을 부르므로, 각 이미지의 프레임 수와 역할에 맞는 원판 스크립트로 [Images.dat - Iscript ID](reference.md#eud-66ec48)·[Images.dat - Use Full Iscript](reference.md#eud-66d4d8)·[Images.dat - Clickable](reference.md#eud-66c150)을 함께 바꾼다.
- **굴착기 정제소**([Refinery](reference.md#dat-sprites-263) → 이미지 `756`): 3프레임 회전과 `Death`(`wait 1; end`)가 있는 스크립트 `112`, `Full = 0`, `Clickable = 1`. 생성 뒤 [Resource - Resource Count](reference.md#cunit-d0)에 가스 `5000`을 채워 SCV가 실제로 가스를 캔다. 파괴되면 원판 정제소처럼 베스핀 간헐천으로 돌아간다.
- **감시탑 터렛**([Missile Turret (Base)](reference.md#dat-sprites-259) → 이미지 `795`): 1프레임 유지와 대공 발사·`Death`가 있는 스크립트 `120`, `Full = 1`, `Clickable = 1`.
- **레이더 벙커**([Bunker](reference.md#dat-sprites-262) → 이미지 `779`): 1프레임 유지와 테란 대형 폭발·잔해 `Death`가 있는 스크립트 `116`, `Full = 0`, `Clickable = 1`.

```eps
function applyOutpostPatch() {
    if (saved == 0) init();
    // 굴착기 정제소: 3프레임 회전 + Death(112)
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_DRILL * 4, ISC_DRILL_ROTATE_SAFE);
    bwrite(IMAGE_FULLISC_TBL  + IMG_DRILL,     0);
    bwrite(IMAGE_CLICK_TBL    + IMG_DRILL,     1);
    writeSpriteImageSafe(SPR_REFINERY, IMG_DRILL);
    // 감시탑 터렛(795 -> 120, Full=1) · 레이더 벙커(779 -> 116, Full=0)도 같은 방식
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_TOWER * 4, ISC_TOWER_AA_FIRE_SAFE);
    bwrite(IMAGE_FULLISC_TBL  + IMG_TOWER,     1);
    bwrite(IMAGE_CLICK_TBL    + IMG_TOWER,     1);
    writeSpriteImageSafe(SPR_TURRET, IMG_TOWER);
}
```

### ③ 폭파 시연 — 야마토포와 시즈 포격 분담
`[K]` 장면에서는 적 배틀크루저 2기가 오더 113([Use Ability (Yamato Gun)](reference.md#dat-orders-113))으로 굴착기 정제소를 집중 타격하고, 적 시즈 탱크 4기가 두 대씩 나뉘어 감시탑 터렛 2기와 레이더 벙커 2기를 포격한다. 세 이미지 모두 유효한 `Death` 스크립트를 갖추고 있어 5채가 연달아 파괴된 뒤에도 게임이 정상 이어진다.

## 주의 사항
- **장식 이미지의 `Death` 누락을 반드시 막는다.** 원래 장식용 스크립트(`401`·`337`)를 그대로 파괴 가능한 건물에 연결하면 파괴 시 없는 `Death` 헤더로 점프한다. 프레임 수(3프레임·1프레임)를 넘지 않고 `Death`가 있는 스크립트(`112`·`120`·`116`)로 교체한다.
- **`Sprites.dat - Image` 쓰기는 999 미만만 허용한다.** 엔진 경계 검사 때문에 같은 4바이트 안의 두 이미지 번호가 모두 `999` 미만이어야 쓰기가 통과한다.
- **실전 기지 교체는 전역 DAT 12개 칸을 바꾼다.** A구역의 `THG2` 장식 21개는 순수 맵 배치이지만, B구역의 실전 건물은 정제소·터렛·벙커 스프라이트와 세 이미지 표를 공유하므로 초기화 시 12개 칸을 모두 복구한다.
- **멀티플레이에서는 기지 교체와 복구를 동기로 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 전환은 혼자 테스트하는 용도로 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
