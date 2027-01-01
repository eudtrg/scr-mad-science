# 포신 끝이 허공에 그리는 3색 빛 컴퍼스

## 영상 설명
어두운 황혼 지형 왼쪽에 시즈 탱크 세 기가 정삼각형으로 고정돼 있고, 오른쪽에는 레이스 한 기가 대기한다. 화면 아래 HUD는 현재 단계와 공중에 찍힌 발광 점의 개수(`Light Dots`)를 보여 준다.

- **전개와 부착**: 시즈 탱크 세 기가 다리를 내리고 동쪽 비무장 커세어를 겨냥하면, 세 포탑과 레이스에 차례로 발광 붓이 붙는다.
- **3색 컴퍼스와 8자 리본**: 커세어가 16개 경유점을 도는 동안 세 시즈 탱크는 차체 이동 `0`픽셀을 유지하며 포신 끝으로 금색·청록·연두 3색 원을 그린다. 오른쪽 레이스는 12개 경유점 8자 비행을 하며 기수 끝에 청록 리본을 남긴다.
- **분리와 마무리**: 네 기체에서 붓을 떼고 커세어가 퇴장하면 레이스가 위로 빠져 완성된 도형을 보여 준다. `[J]`는 광점을 회수해 다시 시작하고, `[L]`은 화면 밖 파일런 회수 경로로 광점을 거둬들이고 표를 원판으로 복구한다.

## 개념
```
 ① 특수 부착(imgolorig 543) ── 배틀크루저 시전 동작(애니메이션 7)을 1틱 빌려 자식 이미지 543을 붙임
     │                         엔진이 포탑(stankt.loa)·레이스(phoenix.lol)의 LO 좌표를 매 방향 갱신
     ▼
 ② 주기적 스탬핑(sprol)    ── 이미지 543의 스크립트를 249(3틱마다 309) / 232(2틱마다 373) 루프로 교체
     │                         세 포탑은 mod-3 위상차로 스프라이트 309의 그림을 금·청록·연두로 순환
     ▼
 ③ 고정 표시와 정리        ── 찍힌 광점은 대기 스크립트(289)로 초기화 전까지 유지
                               붓 제거는 오더 174 재구축, 광점 회수는 파일런 보조 스프라이트 경로 사용
```

### ① LO 추적 붓 부착 — 포신·기수 끝 좌표를 엔진이 계산한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

배틀크루저 스크립트 `66`의 시전 동작(애니메이션 `7`) 안에는 야마토 충전 구슬을 붙이는 `imgolorig(543)` 명령이 들어 있다. 이 명령은 같은 스프라이트 아래에 자식 이미지 `543`을 만들며 특수 오프셋(LO) 추적 비트를 켠다. 주 이미지가 특수 LO 파일을 갖고 있으면(시즈 포탑 `254`는 `stankt.loa`, 레이스 `243`은 `phoenix.lol`), 방향이 바뀔 때마다 엔진이 첫 좌표쌍을 읽어 자식 이미지 `543`의 상대 좌표를 자동으로 갱신한다.
- 생성 순간에만 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `66`, [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `1`로 바꾸고 즉시 원판으로 되돌린다. 배틀크루저 그림자 `219`는 스크립트 `250`(`wait 2`, `end`)으로 막는다.
- 붓을 켤 때는 [Orders.dat - Energy Technology](reference.md#eud-664e00) `44`, [Orders.dat - Animation](reference.md#eud-664d40) `7`로 맞춘 오더 144([Use Ability (Plague)](reference.md#dat-orders-144))를 자기 발밑에 1틱 건다. 이동·목표 좌표를 현재 [Position X](reference.md#cunit-28)·Y에 맞추고 [Movement Flags](reference.md#cunit-20)의 회전·중단 불가 비트를 비워 1틱 안에 [Main Order State](reference.md#cunit-4e)가 `2`로 넘어가게 한다.
- 좌표 계산이 생략되는 대상은 광점이 찍힐 포신·기수 끝 위치이며, 커세어의 원 궤도와 레이스의 8자 경로는 경유점 배열과 거리 판정으로 유도한다.

```eps
function armAttachBrush(u, brushIscriptId) {
    if (u == 0) return 0;
    bwrite(IMAGES_FULL_ISC + IMG_BRUSH_NIB, 0);          // 543: 본체 상태 변화에 끊기지 않음
    dwwrite(IMAGES_ISCRIPT + IMG_BRUSH_NIB * 4, brushIscriptId); // 249(3틱) 또는 232(2틱)
    var ux = wread(u + 0x28); var uy = wread(u + 0x2A);  // 현재 좌표에 목표·경유점 일치
    wwrite(u + 0x10, ux); wwrite(u + 0x12, uy);
    wwrite(u + 0x18, ux); wwrite(u + 0x1A, uy);
    wwrite(u + 0x1C, ux); wwrite(u + 0x1E, uy);
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);
    dwwrite(u + 0x5C, 0); bwrite(u + 0x57, 0);
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);            // 회전·중단 불가 비트 해제
    bwrite(u + 0x4E, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, ORD_ATTACH_CAST);                   // 오더 144: 애니메이션 7 실행
    return 1;
}
```

### ② 주기적 스탬핑과 3색 분배 — 붓 하나가 세 색을 나눠 찍는다
자식 이미지 `543`의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 두면 본체가 대기·추적·이동을 오가도 자식 스크립트가 끊기지 않는다. 포탑에는 `3`틱마다 독립 효과 스프라이트 `309`를 찍는 스크립트 `249`를, 레이스에는 `2`틱마다 스프라이트 `373`을 찍는 스크립트 `232`를 연결한다.
- 세 포탑의 붓 부착 시점을 `mod 3`으로 한 틱씩 어긋나게 두면 탱크 0·1·2의 `sprol 309`가 서로 다른 프레임에 발동한다. 매 프레임 다음 틱 차례에 맞춰 [Sprites.dat - Image](reference.md#eud-666160) `309`를 금(`531`, [Images.dat - Drawing Function](reference.md#eud-669e28) `9`)·청록(`524`, `9`)·연두(`523`, `13`)로 바꿔 세 원을 나눠 찍는다.
- 세 광점 이미지의 스크립트는 `wait 125` 무한 반복(`289`)으로 두어 초기화 전까지 남긴다.
- 포탑([Sub Unit](reference.md#cunit-70))은 [Units.dat - Air Weapon](reference.md#eud-6616e0)에 시즈포를 연결하고 [Weapons.dat - Target Flags](reference.md#eud-657998) `3`·[Weapons.dat - Minimum Range](reference.md#eud-656a18) `0`으로 연 뒤, [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)을 `15`로 눌러 발사 없이 [Attack (Subunit)](reference.md#dat-orders-22) 회전만 유지한다.

```eps
function prepareNextTurretStampColor() {
    if (goldModLocked == 0) { T.setTurretStampImage(T.IMG_DOT_GOLD); return; }
    var nextMod = (tick + 1) % 3;                        // 다음 틱 유닛 갱신에 맞춰 309 그림 교체
    if (nextMod == goldMod) T.setTurretStampImage(T.IMG_DOT_GOLD);
    else if (nextMod == (goldMod + 1) % 3) T.setTurretStampImage(T.IMG_DOT_CYAN);
    else T.setTurretStampImage(T.IMG_DOT_GREEN);
}
```

### ③ 붓 분리와 광점 회수 — 두 대상을 다른 경로로 정리한다
그리기를 마친 뒤 붓 이미지를 떼는 일과 허공에 남은 광점을 지우는 일은 작동 대상이 다르다.
- **포신·기수 붓 분리**: 주 이미지 스크립트를 `289`(전체 스크립트 `0`)로 두고 [Order Signal](reference.md#cunit-4f) `1`과 오더 174([Warp In (Unused)](reference.md#dat-orders-174))를 1틱 걸면, 방향을 유지한 채 자식 `543`을 걷어 낸다. 다음 틱에 주 이미지 표를 원복하고 포탑은 [Guard (Subunit)](reference.md#dat-orders-4), 레이스는 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 돌린다.
- **독립 광점 회수**: 스프라이트 풀([Sprite ID](reference.md#csprite-08))에서 `309`·`373` 주소를 모아 최대 `24`개씩 화면 밖 파일런의 보조 스프라이트 칸(`0xD0`)에 연결하고 `RemoveUnit`으로 치운다. 3틱 뒤 스프라이트 ID를 `0`으로 비우고 모든 표를 원복한다.

## 주의 사항
- **독립 효과 풀은 유한하다.** 대기 스크립트 `289`로 쌓이는 광점을 방치하면 풀이 차 새 점 생성이 실패하므로 붓 분리와 회수 주기로 개수를 관리한다.
- **전역 DAT 표는 모든 플레이어가 공유한다.** 포탑·레이스·스프라이트 `309`/`373`·오더 `144` 변경은 다른 유닛과 겹치지 않게 묶고 초기화 시 원복한다.
- **회수 구간에는 같은 슬롯 재사용을 피한다.** 파일런 보조 스프라이트 회수는 3틱 대기 뒤 ID를 비우므로 초기화 시점에 일괄 실행한다.
- **멀티플레이에서는 키 입력을 동기화한다.** 시연은 로컬 [Virtual Key Array](reference.md#eud-596a18) 입력을 동맹 패킷으로 전파해 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
