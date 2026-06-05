"""
AI Detection service for analyzing video frames and detecting objects.
Simulates YOLOv11 detection for demonstration purposes.
"""

import time
import random
import threading
from datetime import datetime
from typing import Optional, Callable, List, Dict, Any
from dataclasses import dataclass

from drone_monitor.core.config import get_config
from drone_monitor.core.logger import get_logger
from drone_monitor.database.models import Detection, DetectionType, RiskLevel, db


logger = get_logger(__name__)


@dataclass
class DetectionResult:
    """Result of an AI detection analysis."""
    detection_type: str
    confidence: float
    bounding_box: tuple  # (x, y, width, height)
    risk_level: str
    timestamp: str


class DetectionService:
    """Service for AI-powered object detection."""
    
    def __init__(self):
        self.config = get_config().ai_detection
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._detection_callbacks: List[Callable[[Detection], None]] = []
        
        # Detection types with their risk levels
        self._detection_types = {
            "person": RiskLevel.MEDIUM,
            "vehicle": RiskLevel.MEDIUM,
            "animal": RiskLevel.LOW,
            "fire": RiskLevel.CRITICAL,
            "smoke": RiskLevel.HIGH,
            "intrusion": RiskLevel.HIGH
        }
    
    def start(self):
        """Start the detection service."""
        if self._running:
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._detection_loop, daemon=True)
        self._thread.start()
        logger.info("Detection service started")
    
    def stop(self):
        """Stop the detection service."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        logger.info("Detection service stopped")
    
    def _detection_loop(self):
        """Main detection loop (simulates random detections)."""
        while self._running:
            try:
                # Random detection interval (5-15 seconds)
                interval = random.randint(5, 15)
                time.sleep(interval)
                
                if self._running and random.random() < 0.3:  # 30% chance of detection
                    self._simulate_detection()
                    
            except Exception as e:
                logger.error(f"Error in detection loop: {e}")
    
    def _simulate_detection(self):
        """Simulate a detection event."""
        # Random detection type
        detection_type = random.choice(list(self._detection_types.keys()))
        risk_level = self._detection_types[detection_type]
        
        # Random confidence
        confidence = random.uniform(0.5, 0.98)
        
        # Create detection object
        detection = Detection(
            timestamp=datetime.now().isoformat(),
            detection_type=detection_type,
            confidence=confidence,
            risk_level=risk_level.value,
            latitude=40.416775 + random.uniform(-0.01, 0.01),
            longitude=-3.703790 + random.uniform(-0.01, 0.01),
            altitude=random.uniform(30, 100),
            description=f"{detection_type.capitalize()} detectado en el área de vigilancia"
        )
        
        # Save to database
        detection_id = db.save_detection(detection)
        detection.id = detection_id
        
        # Notify callbacks
        for callback in self._detection_callbacks:
            callback(detection)
        
        logger.info(f"Detection: {detection_type} (confidence: {confidence:.2f})")
    
    def register_detection_callback(self, callback: Callable[[Detection], None]):
        """Register callback for new detections."""
        if callback not in self._detection_callbacks:
            self._detection_callbacks.append(callback)
    
    def analyze_frame(self, frame: Any) -> List[DetectionResult]:
        """
        Analyze a video frame for detections.
        
        Args:
            frame: Video frame data
        
        Returns:
            List of detection results
        """
        # This would use YOLOv11 in production
        # For now, return empty list (simulated in detection loop)
        return []
    
    def get_detection_stats(self) -> Dict[str, Any]:
        """Get detection statistics."""
        detections = db.get_detections(limit=1000)
        
        stats = {
            "total": len(detections),
            "by_type": {},
            "by_risk": {},
            "recent": []
        }
        
        # Count by type
        for detection in detections:
            dtype = detection.detection_type
            stats["by_type"][dtype] = stats["by_type"].get(dtype, 0) + 1
            
            risk = detection.risk_level
            stats["by_risk"][risk] = stats["by_risk"].get(risk, 0) + 1
        
        # Get recent detections
        recent = db.get_detections(limit=5)
        stats["recent"] = [
            {
                "type": d.detection_type,
                "time": d.timestamp,
                "risk": d.risk_level
            }
            for d in recent
        ]
        
        return stats


# Singleton instance
detection_service = DetectionService()
