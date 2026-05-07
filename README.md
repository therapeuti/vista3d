# VISTA3D 신장 세그멘테이션

NV-Segment-CT(VISTA3D)를 이용한 신장(kidney) 세그멘테이션 프로젝트.

## 프로젝트 구조

```
vista3d/
  datasets/              # CT 데이터 (.nii.gz)
  NV-Segment-CTMR/       # 공식 저장소 클론
    NV-Segment-CT/        #   CT 전용 모델 (132개 클래스)
    NV-Segment-CTMR/      #   CT+MRI 모델 (345개 이상 클래스)
  check-cuda.py           # CUDA 확인 스크립트
```

## 환경 설정

```cmd
conda create -y -n vista3d-nv python=3.11
conda activate vista3d-nv
```

### PyTorch CUDA 버전 설치 (중요)

`requirements.txt`로 torch를 설치하면 CPU 버전이 깔릴 수 있으므로, **반드시 CUDA 버전을 먼저 설치**해야 합니다.

```cmd
:: nvidia-smi로 CUDA 버전 확인 후 맞는 버전 설치
:: 정확한 명령은 https://pytorch.org/get-started/locally/ 에서 생성

:: CUDA 12.1인 경우 (NV-Segment-CT용: torch 2.0.1)
pip install torch==2.0.1 --index-url https://download.pytorch.org/whl/cu121

:: CUDA 12.1인 경우 (NV-Segment-CTMR용: torch 2.1.2)
pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu121
```

### 나머지 의존성 설치

```cmd
cd NV-Segment-CTMR\NV-Segment-CT
pip install -r requirements.txt --no-deps
```

> `--no-deps`를 붙여야 requirements.txt�� torch를 CPU 버전으로 덮어쓰지 않습니다.
> 이미 CPU 버전이 설치된 경우 위 torch 명령에 `--force-reinstall`을 추가하면 됩니다.

## CUDA 확인

```cmd
python check-cuda.py
```

`torch.cuda.is_available()`가 `True`여야 합니다. `False`가 나오면 CPU 버전이 설치된 것이므로 위 PyTorch 설치를 다시 진행합니다.

## 모델 가중치 다운로드

```cmd
cd NV-Segment-CTMR\NV-Segment-CT
mkdir models
pip install huggingface_hub[cli]
```

> Windows에�� SSL 인증서 오류(`SSL_CERT_FILE` 관련)가 발생하면 다운로드 전에 환경변수를 해제합니다:
> ```cmd
> set SSL_CERT_FILE=
> ```

```cmd
hf download nvidia/NV-Segment-CT --local-dir models/
move models\vista3d_pretrained_model\model.pt models\model.pt
```

## 추론(Inference) 실행

모든 명령은 `NV-Segment-CTMR\NV-Segment-CT\` 디렉토리에서 실행합니다.

### 전체 자동 세그멘테이션 (132개 클래스)

```cmd
python -m monai.bundle run --config_file configs/inference.json ^
  --input_dict "{'image':'../../datasets/S003_image_A.nii.gz'}"
```

### 신장만 세그멘테이션

```cmd
python -m monai.bundle run --config_file configs/inference.json ^
  --input_dict "{'image':'../../datasets/S003_image_A.nii.gz','label_prompt':[5,14]}"
```

### 신장 + 신장 낭종

```cmd
python -m monai.bundle run --config_file configs/inference.json ^
  --input_dict "{'image':'../../datasets/S003_image_A.nii.gz','label_prompt':[5,14,116,117]}"
```

### 인터랙티브 (포인트 클릭 기반)

```cmd
python -m monai.bundle run --config_file configs/inference.json ^
  --input_dict "{'image':'../../datasets/S003_image_A.nii.gz','points':[[128,128,16]],'point_labels':[1]}"
```

포인트 레이블: `1`(양성), `0`(음성), `2`(겹치는 클래스 음성), `3`(특수 클래스 양성)

### 일괄 처리

```cmd
python -m monai.bundle run ^
  --config_file="['configs/inference.json','configs/batch_inference.json']" ^
  --input_dir="../../datasets/" --output_dir="../../datasets/output/"
```

## 신장 관련 레이블 번호

| 레이블 | label_prompt |
|--------|-------------|
| 오른쪽 신장 (right kidney) | 5 |
| 왼쪽 신장 (left kidney) | 14 |
| 왼쪽 신장 낭종 (left kidney cyst) | 116 |
| 오른쪽 신장 낭종 (right kidney cyst) | 117 |

## 주요 종양 레이블

| 레이블 | label_prompt |
|--------|-------------|
| 폐 종양 (lung tumor) | 23 |
| 췌장 종양 (pancreatic tumor) | 24 |
| 간 종양 (hepatic tumor) | 26 |
| 대장암 원발 (colon cancer primaries) | 27 |
| 골 병변 (bone lesion) | 128 |

## 결과 시각화 (3D Slicer)

NV-Segment-CT는 CLI 전용이므로 3D Slicer와 실시간 연동은 되지 않습니다.
추론 결과로 생성된 `.nii.gz` 파일을 3D Slicer에서 불러와 확인하는 방식입니다.

1. 3D Slicer 실행
2. `File` > `Add Data` > 원본 CT와 결과 세그멘테이션 `.nii.gz` 파일 로드
3. 세그멘테이션 마스크를 Labelmap으로 오버레이하여 확인

## 참고 링크

- VISTA 공식 저장소: https://github.com/Project-MONAI/VISTA/tree/main/vista3d
- NV-Segment-CT/CTMR: https://github.com/NVIDIA-Medtech/NV-Segment-CTMR
- 모델 가중치: https://huggingface.co/nvidia/NV-Segment-CT
- PyTorch 설치: https://pytorch.org/get-started/locally/
