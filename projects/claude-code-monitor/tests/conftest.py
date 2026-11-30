import sys
from pathlib import Path

# 테스트 파일이 어디서 실행되든 `import generate_content`가 되도록 프로젝트 폴더를 경로에 넣는다.
sys.path.insert(0, str(Path(__file__).parent.parent))
