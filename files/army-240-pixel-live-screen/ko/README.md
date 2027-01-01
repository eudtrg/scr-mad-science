# 50색 회전 고리로 싸우는 아칸 군단

## 영상 설명
P2 아칸 50기가 화면 중앙에 10×5 격자로 정렬해 있으며, 모두 서로 다른 50가지 팀색 회전 고리를 두른다. 화면 아래 글씨는 현재 장면, 살아 있는 고리 수, 쓰러뜨린 적 수와 조작 키를 보여 준다.

- **격자 정렬(시작)**: 50기 아칸이 Space Platform 팔레트에서 뽑은 50가지 고유 색을 96틱 동안 유지한다.
- **세 겹 궤도 군무**: 바깥 26기(시계 방향), 중간 16기(반시계 방향), 안쪽 8기(시계 방향)가 일반 이동 오더로 타원 궤도를 돌며 2틱마다 50색 물결이 한 칸씩 흐른다.
- **`[K]` 전면전**: P2 아칸 50기가 동쪽으로 어택땅해 P4 저글링·히드라리스크·마린 대군(두 차례 최대 176기)과 원판 무기 [Psionic Shockwave (Normal)](reference.md#dat-weapons-70)로 교전한다. 교전 중에도 2틱마다 색 물결이 이어진다.
- **`[J]` 다시 재생**: 그리기 방식을 원복하고 양쪽 유닛과 데스를 비운 뒤 50색 군단을 처음부터 다시 세운다.

## 개념
```
 ① 색 도장 봉인    ── 맵 시작 시 THG2 씨앗 스프라이트 50개(Player ID 14~63)를 찾아
        │             빈 스프라이트 목록에서 영구 분리해 도장으로 보관한다
        ▼
 ② 변신으로 계승   ── 아칸 50기의 초기 스프라이트를 지우고 도장을 끼운 뒤
        │             오더 42로 같은 아칸으로 변신시켜 14~63번 색 번호를 물려준다
        ▼
 ③ 외형 정리       ── 바깥 구름(134)은 방식 3, 안쪽 핵(135)은 방식 6으로 두고
        │             회전 고리(136)는 원판 방식 0을 유지해 50색 고리를 살린다
        ▼
 ④ 2틱 색 물결     ── 14~63번이 읽는 통계 바이트 50칸을 2틱마다 한 칸씩 회전한다
```

### ① 색 도장 봉인 — 14~63번 소유자 스프라이트를 확보한다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

스프라이트의 [Player ID](reference.md#csprite-0a)에 EUD로 `12` 이상을 직접 쓰면 엔진이 무시한다. 대신 맵 로드 시 CHK `THG2`로 배치한 독립 스프라이트([Glave Wurm Trail](reference.md#dat-sprites-367)) 50개는 소유자 바이트 `14`~`63`을 그대로 안고 태어난다.
- 맵 시작 직후 스프라이트 풀을 훑어 [Sprite ID](reference.md#csprite-08)가 `367`이고 소유자가 `14`~`63`인 50개 주소를 `stamp[]`에 기록한다.
- 씨앗 스프라이트 재생이 끝나 빈 목록으로 들어가면 앞뒤 연결([Previous Entry](reference.md#csprite-00)·[Next Entry](reference.md#csprite-04))이 모두 채워진다. 이때 앞뒤를 서로 잇고 도장의 두 연결을 `0`으로 끊어 빈 목록에서 영구 분리한다.
- 분리된 도장 50개는 게임 끝까지 다른 유닛에 재할당되지 않으므로, 아칸 군단을 몇 번을 다시 만들어도 같은 도장을 재사용한다.

### ② 변신으로 계승 — 아칸 50기에 50가지 색 칸을 물려준다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

아칸을 만든 뒤 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 잠깐 `250`(`wait 2; end`)으로 바꿔 초기 스프라이트가 스스로 사라지게 한다. [Sprite](reference.md#cunit-0c)가 비면 보관해 둔 도장을 끼우고 같은 종류([Protoss Archon](reference.md#dat-units-68))로 오더 42([Unit Morph](reference.md#dat-orders-42))를 실행한다.
- 변신 직전 [Units.dat - Construction Animation](reference.md#eud-6610b0)을 `0`으로 비우고, [Build Queue 1](reference.md#cunit-98)에 `68`, [Build Queue Slot](reference.md#cunit-a4)에 `0`, [Main Order State](reference.md#cunit-4e)에 `2`, [Order Signal](reference.md#cunit-4f)에 비트 `4`를 세팅한다.
- 변신 완료 루틴은 직전 스프라이트의 [Player ID](reference.md#csprite-0a)를 새 아칸 스프라이트에 그대로 복사한다. 유닛의 [Player ID](reference.md#cunit-4c)는 P2로 유지되면서 표시 색 슬롯만 `14`~`63`으로 갈린다.
- 다음 프레임에 중복 증가한 [Completed Unit Counts Table](reference.md#game-5cf4)을 `1`씩 빼고, 도장 위치에 생긴 아칸들을 원래 격자 좌표로 옮긴다.

```eps
function wearStamps() {
    cloakBirth();
    for (var i = 0; i < PIXELS; i++) {
        var u = unitOf[i];
        if (u != 0) {
            var uid = wread(u + 0x64);
            dwwrite(BIRTH_IMAGE + uid * 4, 0);        // 건설 애니메이션 비우기
            dwwrite(u + 0x0C, stamp[i]);              // 색 도장 스프라이트 장착
            wwrite(u + 0x98, uid);                    // Build Queue 1 = Archon
            bwrite(u + 0xA4, 0);                      // Build Queue Slot = 0
            bwrite(u + 0x4E, 2);                      // Main Order State = 2
            bwrite(u + 0x4F, bread(u + 0x4F) | 4);    // Order Signal 완료 비트
            bwrite(u + 0x4D, ORDER_MORPH);            // Unit Morph (42)
        }
    }
}
```

### ③ 외형 정리와 2틱 색 물결 — 고리만 살리고 통계 바이트 50칸을 돌린다
변신이 아칸의 합체 프레임을 거쳐 하위 이미지를 붙이는 동안 [Images.dat - Drawing Function](reference.md#eud-669e28)을 조정한다. 바깥 구름([Archon Energy](reference.md#dat-images-134))은 은폐 굴절 방식 `3`으로 두어 원래 파란색을 없애고 일렁임만 남기며, 안쪽 핵([Archon Being](reference.md#dat-images-135))은 반투명 방식 `6`으로 두어 공격 스크립트 `148`을 그대로 살린다. 회전 고리([Archon Swirl](reference.md#dat-images-136))는 원판 방식 `0`과 15프레임 회전 스크립트 `149`를 그대로 써 팀색 비중이 높은 회전 고리에 원화 음영이 섞인 50색이 드러난다.
- 슬롯 `8` 이상은 확장색 표를 건너뛰고 [Unit Color Table](reference.md#game-2c86) 기준 `8 × 슬롯` 오프셋의 바이트를 타일셋 팔레트 번호로 읽는다.
- 슬롯 `14`~`63`은 논리 주소 `0x581DE6`~`0x581F6E`(8바이트 간격)로, [Unit Count for Score](reference.md#game-2d54)·[Score Unit Total](reference.md#game-2de4)·[Score Kill Total](reference.md#game-2e14)·[Building Count for Score](reference.md#game-2ea4) 등 점수·통계 4바이트 칸의 세 번째 바이트와 겹친다.
- 이 맵은 P2와 P4만 유닛을 소유해 홀수 플레이어의 해당 통계 바이트가 건드려지지 않는다. 궤도와 전투 장면에서는 2틱마다 50칸의 팔레트 번호를 한 칸씩 밀어 100틱 주기의 색 물결을 만들고, 매 틱 덮어쓰기 여부를 검사한다.

```eps
function setPixel(i, palette) {
    shown[i] = palette;
    // Unit Color Table(0x581D76) + 8 * (14 + i)의 세 번째 바이트만 마스크 쓰기
    SetMemoryXEPD(EPD(COLOR_CELL - 2) + (FIRST_OWNER + i) * 2, SetTo, palette * 65536, 0xFF0000);
}
```

## 주의 사항
- **14~63번 색 칸은 다른 플레이어의 점수·통계 메모리를 빌려 쓴다.** P1·P3·P5 등 홀수 플레이어가 유닛을 생산하거나 건물을 짓는 맵에서는 통계 갱신과 색 바이트가 충돌한다. 유닛을 소유하는 플레이어를 짝수 슬롯(P2·P4)으로 제한하거나 충돌하지 않는 구간만 골라 쓴다.
- **색 도장 분리는 첫 유닛 생성 전에 끝낸다.** 빈 스프라이트 목록에서 50개를 떼어 내기 전에 다른 유닛이 태어나면 도장 슬롯을 빼앗길 수 있다.
- **아칸 충돌 크기와 그리기 방식은 전역 표를 쓴다.** 시연은 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)에서 아칸 충돌 상자를 19×19로 줄여 50기를 촘촘히 세우고, 합체 프레임이 지난 48틱째에 그리기 방식을 원복한다.
- **멀티플레이에서는 변신·도장 연결을 동기 구간에서 실행한다.** 시연의 `[J]`·`[K]` 키는 혼자 테스트하는 용도로 [Virtual Key Array](reference.md#eud-596a18)를 직접 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
