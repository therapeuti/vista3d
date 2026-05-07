import torch

print(torch.__version__)           # PyTorch 버전
print(torch.cuda.is_available())   # True여야 GPU 사용 가능
print(torch.cuda.get_device_name(0))  # GPU 이름 출력
print(torch.version.cuda)          # PyTorch가 인식하는 CUDA 버전