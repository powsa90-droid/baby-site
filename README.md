# 육아사전 (baby.saenghwal-note.com)

육아에 드는 돈·물건·시간을 계산하고 고르는 도구 모음. 생활노트의 하위 도메인.

- 사이트 설정·메뉴: `data/config.json`
- 기저귀 가격: `data/diapers.json` (주 1회 갱신 작업이 이 파일만 고친다)
- 국민템 사용 시기(육아용품+장난감): `data/gear.json` (`cats`가 종류 순서)
- 기저귀는 `stage`(단계)로 묶고, 단계 설명은 `stages`, 브랜드별 권장 체중은 `sizes`, 브랜드 특징은 `brands`(`brand`,`note`)
- 공통 스타일·스크립트: `src/assets/`

## 빌드
```
python3 build.py
```
`site/`가 만들어진다. Cloudflare Pages 설정은 빌드 명령 `python3 build.py`, 출력 폴더 `site`. `site/`는 저장소에 올리지 않는다(배포 때마다 새로 만든다).

## 데이터 원칙
가격은 판매처 상품 페이지, 사용 기준은 제조사 페이지에서 확인한 값만 넣고 `checked`(확인일)와 `url`/`src`를 함께 적는다. 확인하지 못한 값은 `null`로 둔다.
