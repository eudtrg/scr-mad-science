# 원판에 남은 커세어 지상 공격과 양날개 전기포

> 원판 데이터에 살아 있는 커세어 지상 공격 동작과 68프레임 양날개 전기포 그림을 중성자 섬광 무기에 연결한다. 공중만 쏘던 커세어가 사거리 8타일 유도 전기포로 지상 기갑과 건물, 공중 편대까지 공격한다.

![시연 영상](result/video.mp4)

## 영상 설명
어두운 우주 정거장 갑판 위에서 P1 커세어 편대가 P2 기계·프로토스 표적을 상대로 세 장면을 번갈아 시연한다. 시연용 적군은 체력·보호막을 낮춰 조정하고 반격 무기 쿨다운을 `25`로 묶어 전기포 궤적에 집중할 수 있게 했다. 하단 HUD는 현재 장면과 파괴된 표적 수를 보여 준다.

- **`[H]` Stock vs Beta**: 서쪽 커세어 5기가 6~8타일 떨어진 드라군 3기·시즈 탱크 3기 앞에서 처음 1.5초(`36`틱) 동안 원판 상태 그대로 한 발도 쏘지 못하고 대기한다. 표를 바꾸는 순간 푸른 양날개 전기포가 7~8타일을 날아가 지상 기갑 6기를 모두 격파한다.
- **`[J]` 360 Radial Salvo**: 중앙 커세어 6기가 360도 둘레에 배치된 지상 6기(드라군 3·시즈 탱크 3)와 공중 6기(배틀크루저 2·스카웃 4)를 구역별로 나눠 사방으로 전기포를 쏜다.
- **`[K]` Base Siege Finale**: 서쪽 초승달 진형의 커세어 8기가 파일런 2기·넥서스 1기·포톤 캐논 5기로 이뤄진 기지를 8타일 밖에서 포격해 건물 8채를 무너뜨린다.

## 개념
```
 ① 지상 무기 연결 ── 커세어(60)의 Ground Weapon = 100 · Max Hits (Ground) = 1
     │               본체 스크립트 369에 지상 공격 시작·반복 동작이 원래 선언돼 있어 바로 작동
     ▼
 ② 무기·비행체 재조합 ── 무기 100 표적 플래그 지상+공중(3) · 사거리 256 · 유도(1) · 쿨다운 12
     │                   비행체 206 스프라이트 507(68프레임 양날개 전기포) · 저속 순항(1600)
     ▼
 ③ 68프레임 재생과 착탄 정리 ── 이미지 932 스크립트 381(17방향×4단계 + 피해 처리)
                                착탄 덧그림 963은 스크립트 250 + 그리기 방식 3으로 깔끔히 종료
```

### ① 숨겨진 지상 공격 동작 활성화 — 본체 스크립트는 이미 준비돼 있다
→ 개념 카드: [이미지와 iscript](../../concepts/iscript.md) · [무기 동작과 주문 오더 공격](../../concepts/spell-weapons.md)

원판 커세어(`60`)는 [Units.dat - Ground Weapon](ref:eud-6636b8)이 `130`(없음)이고 [Units.dat - Max Hits (Ground)](ref:eud-6645e0)가 `0`이라 지상 유닛을 공격하지 못한다. 하지만 본체 스크립트 `369`에는 지상 공격 시작과 반복 동작이 그대로 남아 있어, 무기 칸만 채워 주면 고인돌 없이 지상 공격을 실행한다.
- 커세어의 지상 무기를 공중 무기와 같은 `100`번(중성자 섬광)으로 두고 지상 타격 횟수를 `1`로 바꾼다.
- 무기 `100`의 [Weapons.dat - Target Flags](ref:eud-657998)에 지상 비트(`0x02`)를 더해 공중·지상 겸용(`3`)으로 연다. [Weapons.dat - Maximum Range](ref:eud-657470)는 원판 `160`에서 `256`(8타일)으로 늘리고, [Weapons.dat - Behavior](ref:eud-656670)를 즉발(`2`)에서 유도 비행(`1`)으로, [Weapons.dat - Cooldown](ref:eud-656fb8)을 `8`에서 `12`로 조정해 탄이 겹치지 않게 날아가도록 한다.
- 커세어 한 기는 사격 한 번에 표적 하나만 겨냥해 `attackwith`를 한 번 실행한다(무기 `100`의 기본 피해 `5`, 피해 횟수 배수 `1`). `[J]` 장면에서 지상과 공중이 함께 터지는 것은 커세어 6기가 구역별 표적을 나눠 교전하고, 무기 `100`의 범위 피해가 주변을 함께 맞히기 때문이다.

```eps
function applyBetaCorsair() {
    if (saved == 0) init();
    bwrite(UNIT_GND_WEAP + UID_CORSAIR, WEAP_FLARE);      // 커세어 지상 무기 = 100
    bwrite(UNIT_GND_HITS + UID_CORSAIR, 1);               // 지상 최대 타격 = 1
    wwrite(WEAP_TGT_FLAGS + WEAP_FLARE * 2, origTgtFlg | 0x0002); // 공중 + 지상
    dwwrite(WEAP_MAX_RANGE + WEAP_FLARE * 4, LASER_RANGE);        // 사거리 256 (8타일)
    bwrite(WEAP_BEHAVIOR + WEAP_FLARE, 1);                // 유도 비행
    bwrite(WEAP_COOLDOWN + WEAP_FLARE, LASER_COOLDOWN);   // 쿨다운 12
    wwrite(FLINGY_SPRITE + FLINGY_FLARE * 2, SPR_WING_LASER);     // 스프라이트 507
    dwwrite(FLINGY_SPEED + FLINGY_FLARE * 4, LASER_SPEED);        // 속도 1600 (~6.25 px/틱)
    dwwrite(IMG_ISCRIPT + IMG_WING_LASER * 4, ISC_WING_CYCLE);    // 이미지 932 -> 스크립트 381
    dwwrite(IMG_ISCRIPT + IMG_IMPACT_FX * 4, ISC_CLEAN_END);      // 착탄 963 -> 스크립트 250
    bwrite(IMG_DRAW_FUNC + IMG_IMPACT_FX, DF_COLORLESS);          // 그리기 방식 3
    active = 1;
}
```

### ② 68프레임 양날개 전기포와 저속 순항 비행체 연결
→ 개념 카드: [flingy](../../concepts/flingy.md)

원판 스프라이트 `507`은 어느 비행체에도 연결돼 있지 않은 68프레임 양날개 전기포 그림(`elbFireC.grp`, 이미지 `932`, 60×60)을 가리킨다. 68프레임은 17방향씩 네 단계(`0`, `17`, `34`, `51`)로 구성돼 있다.
- 무기 `100`이 쓰는 비행체 `206`의 [Flingy.dat - Sprite](ref:eud-6ca318)를 `506`에서 `507`로 바꾸고, [Flingy.dat - Movement Control](ref:eud-6c9858)을 `1`(무기/부분 이동)로 둔다.
- 전기포가 7~8타일을 35~40틱에 걸쳐 선명하게 날아가도록 [Flingy.dat - Top Speed](ref:eud-6c9ef8) `1600`(프레임당 약 `6.25`픽셀), [Flingy.dat - Acceleration](ref:eud-6c9c78) `1600`, [Flingy.dat - Halt Distance](ref:eud-6c9930) `800`, [Flingy.dat - Turn Radius](ref:eud-6c9e20) `127`을 준다.
- 이미지 `932`의 [Images.dat - Iscript ID](ref:eud-66ec48)를 `381`로 지정하면 4단계 17방향 순환과 착탄 시 피해 처리(`domissiledmg`)가 프레임 초과 없이 동작한다.

### ③ 착탄 잔상 정리와 원판 복구
- 스크립트 `381`의 종료 동작은 착탄 위치에 이미지 `963`을 붙이고 피해를 적용한다. 원판 `963`은 보라색 거품 이펙트이므로, [Images.dat - Iscript ID](ref:eud-66ec48)를 `250`(`wait 2` 뒤 `end`)으로, [Images.dat - Drawing Function](ref:eud-669e28)을 `3`으로 바꿔 이질적인 보라색 잔상 없이 깔끔하게 마무리한다.
- 수정하는 모든 DAT 칸은 `init()`에서 백업하고 `restoreStock()`으로 원판 값에 정확히 되돌린다. `[H]` 장면의 초반 1.5초가 이 복구 상태다.

## 주의 사항
- **모든 플레이어의 커세어와 중성자 섬광에 같이 적용된다.** 유닛·무기·비행체·이미지 표는 전역 공유이므로, 특정 플레이어만 지상 공격을 쓰게 하려면 일반 커세어와 영웅 커세어처럼 무기 행이 다른 유닛을 쓰거나 발사 시점에만 전환한다.
- **무기 100의 원판 기본 피해는 5다.** 시연 영상에서 드라군·탱크·건물이 빠르게 부서지는 것은 시연 무대에서 적 체력·보호막(드라군 `12/10`, 탱크 `18`, 넥서스 `34/34`)을 낮춰 두었기 때문이다. 실전 밸런스에 맞게 [Weapons.dat - Damage Amount](ref:eud-656eb0)를 별도로 조정한다.
- **그림은 양날개 형태지만 실제 탄은 한 발이다.** 한 번의 사격에 생성되는 탄환은 하나이며 표적도 하나다. 편대가 여러 방향을 동시에 쏘려면 각 커세어가 서로 다른 표적을 겨냥해야 한다.
- **멀티플레이에서는 키 입력과 표 변경을 동기 구간에서 처리한다.** 시연은 로컬 [Virtual Key Array](ref:eud-596a18) 입력을 동맹 명령 패킷으로 전파해 모든 클라이언트가 같은 프레임에 DAT 표를 전환한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
