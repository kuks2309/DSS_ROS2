#!/usr/bin/env python3
"""
최적화된 DSS + YOLOv8 실시간 객체 감지 시스템
성능 최적화가 적용된 버전
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
import threading
from collections import deque

class OptimizedDSSYOLO:
    def __init__(self):
        # YOLOv8 모델 초기화 (최적화 설정)
        self.model = YOLO('yolov8n.pt')  # nano 모델 (가장 빠름)
        self.model.to('cuda')
        
        # 최적화 설정
        self.model.overrides['half'] = True  # FP16 사용
        
        # 성능 측정
        self.fps_counter = deque(maxlen=30)
        self.last_time = time.time()
        
        print('✅ 최적화된 YOLOv8 모델 로드 완료')
    
    def detect_optimized(self, image, confidence=0.5):
        """최적화된 객체 감지"""
        start_time = time.time()
        
        # 최적화된 추론
        results = self.model(
            image,
            device='cuda',
            half=True,              # FP16 사용
            imgsz=640,              # 이미지 크기 고정  
            conf=confidence,        # 높은 신뢰도로 후처리 감소
            iou=0.7,               # NMS IoU 임계값
            max_det=50,            # 최대 감지 수 제한 (100→50)
            agnostic_nms=True,     # 클래스 무관 NMS
            verbose=False
        )
        
        # 처리 시간 측정
        process_time = time.time() - start_time
        self.fps_counter.append(1.0 / process_time)
        
        return results, process_time
    
    def get_fps(self):
        """현재 FPS 계산"""
        if len(self.fps_counter) > 0:
            return np.mean(self.fps_counter)
        return 0
    
    def run_camera_test(self):
        """웹캠 테스트 실행"""
        # 테스트 이미지 생성 (실제 카메라 대신)
        test_images = []
        for i in range(10):
            img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            # 가짜 객체 추가 (테스트용)
            cv2.rectangle(img, (100+i*10, 100), (200+i*10, 200), (255, 0, 0), 2)
            test_images.append(img)
        
        print('🚀 최적화된 객체 감지 테스트 시작...')
        print('ESC 키로 종료')
        
        frame_idx = 0
        while True:
            image = test_images[frame_idx % len(test_images)]
            frame_idx += 1
            
            # 최적화된 객체 감지
            results, process_time = self.detect_optimized(image)
            
            # 결과 시각화
            annotated_image = image.copy()
            detection_count = 0
            
            for r in results:
                if len(r.boxes) > 0:
                    detection_count = len(r.boxes)
                    for box in r.boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                        conf = box.conf[0].cpu().numpy()
                        cls = int(box.cls[0].cpu().numpy())
                        name = self.model.names[cls]
                        
                        # 바운딩 박스 그리기
                        cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.putText(annotated_image, f'{name} {conf:.2f}', 
                                  (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # 성능 정보 표시
            fps = self.get_fps()
            cv2.putText(annotated_image, f'FPS: {fps:.1f}', (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.putText(annotated_image, f'Time: {process_time*1000:.1f}ms', (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.putText(annotated_image, f'Objects: {detection_count}', (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            cv2.imshow('Optimized DSS-YOLOv8', annotated_image)
            
            # ESC 키로 종료
            if cv2.waitKey(1) & 0xFF == 27:
                break
            
            # 성능 로그 (10프레임마다)
            if frame_idx % 10 == 0:
                print(f'📊 FPS: {fps:.1f}, 처리시간: {process_time*1000:.1f}ms, 감지: {detection_count}개')
        
        cv2.destroyAllWindows()

def main():
    detector = OptimizedDSSYOLO()
    
    # 성능 벤치마크
    print('\\n=== 성능 벤치마크 ===')
    test_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
    
    total_times = []
    for i in range(10):
        results, process_time = detector.detect_optimized(test_image)
        total_times.append(process_time)
    
    avg_time = np.mean(total_times) * 1000
    avg_fps = 1000 / avg_time
    
    print(f'✅ 평균 처리 시간: {avg_time:.1f}ms')
    print(f'✅ 평균 FPS: {avg_fps:.1f}')
    
    if avg_fps > 15:
        print('🚀 실시간 처리 가능!')
    else:
        print('⚠️  실시간 처리에는 추가 최적화 필요')
    
    # 실시간 테스트 실행
    print('\\n실시간 테스트를 시작하시겠습니까? (y/n)')
    if input().lower() == 'y':
        detector.run_camera_test()

if __name__ == '__main__':
    main()
