#!/usr/bin/env python3
import cv2
import os
import numpy as np
import time
from module.base.logger import Logger

class ImageRecognition:
    def __init__(self, template_folder='images', threshold=0.96, config=None):
        import sys
        import os
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
            self.template_folder = os.path.join(base_path, template_folder)
        else:
            self.template_folder = template_folder
        
        self.threshold = threshold
        self.template_thresholds = {
            'non_catch': 0.97,
            'escape': 0.96,
            'charging': 0.945,
            'with_friend_confirm': 1.0,
            'catch': 0.94
        }
        self.templates = {}
        self.templates_gray = {}
        log_level = 'INFO'
        if config:
            log_level = config.get('logging.level', 'INFO')
        self.logger = Logger(log_level=log_level)
        self.load_templates()
    
    def load_templates(self):
        if not os.path.exists(self.template_folder):
            self.logger.error(f"Template folder not found: {self.template_folder}")
            return
        
        for filename in os.listdir(self.template_folder):
            if filename.endswith('.png') or filename.endswith('.jpg'):
                template_path = os.path.join(self.template_folder, filename)
                template = cv2.imread(template_path)
                if template is not None:
                    template_name = os.path.splitext(filename)[0]
                    self.templates[template_name] = template
                    self.templates_gray[template_name] = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
                    self.logger.info(f"Loaded template: {template_name} (size: {template.shape[:2]})")
    
    def preprocess_image(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        return blurred
    
    def match_image_scaled(self, screenshot, template, template_gray, threshold):
        best_score = -1
        best_loc = None
        best_scale = 1.0
        
        scales = [0.8, 0.9, 1.0, 1.1, 1.2]
        for scale in scales:
            h, w = template.shape[:2]
            new_w = int(w * scale)
            new_h = int(h * scale)
            
            if new_w <= 0 or new_h <= 0:
                continue
            
            resized_template = cv2.resize(template, (new_w, new_h))
            resized_template_gray = cv2.resize(template_gray, (new_w, new_h))
            
            if new_h > screenshot.shape[0] or new_w > screenshot.shape[1]:
                continue
            
            methods = [
                (cv2.TM_CCOEFF_NORMED, "TM_CCOEFF_NORMED"),
                (cv2.TM_CCORR_NORMED, "TM_CCORR_NORMED")
            ]
            
            for method, method_name in methods:
                result = cv2.matchTemplate(screenshot, resized_template, method)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                score = max_val
                
                if score > best_score:
                    best_score = score
                    best_loc = max_loc
                    best_scale = scale
            
            if screenshot.shape[2] == 3:
                screenshot_gray = self.preprocess_image(screenshot)
                for method, method_name in methods:
                    result = cv2.matchTemplate(screenshot_gray, resized_template_gray, method)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    score = max_val
                    
                    if score > best_score:
                        best_score = score
                        best_loc = max_loc
                        best_scale = scale
        
        if best_score >= threshold:
            h, w = template.shape[:2]
            scaled_w = int(w * best_scale)
            scaled_h = int(h * best_scale)
            center_x = best_loc[0] + scaled_w // 2
            center_y = best_loc[1] + scaled_h // 2
            return (best_score, (center_x, center_y))
        
        return (None, None)
    
    def match_image(self, screenshot, template_name, max_retries=10, retry_interval=1, get_new_screenshot=None):
        if template_name not in self.templates:
            self.logger.error(f"Template not found: {template_name}")
            return None
        
        template = self.templates[template_name]
        template_gray = self.templates_gray[template_name]
        
        current_threshold = self.template_thresholds.get(template_name, self.threshold)
        self.logger.debug(f"Start matching {template_name}, threshold: {current_threshold}")
        self.logger.debug(f"Screenshot size: {screenshot.shape[:2]}, template size: {template.shape[:2]}")
        
        h, w = template.shape[:2]
        if h > screenshot.shape[0] * 0.5 or w > screenshot.shape[1] * 0.5:
            self.logger.warning(f"Template {template_name} is too large, may cause matching errors")
        
        current_screenshot = screenshot
        for i in range(max_retries):
            score, pos = self.match_image_scaled(current_screenshot, template, template_gray, current_threshold)
            
            if pos:
                self.logger.info(f"Match successful: {template_name} at {pos}, score: {score:.4f}")
                return pos
            
            if i < max_retries - 1:
                if get_new_screenshot:
                    self.logger.debug(f"Retry {i+1}/{max_retries}: Getting new screenshot")
                    new_screenshot = get_new_screenshot()
                    if new_screenshot is not None:
                        current_screenshot = new_screenshot
                        self.logger.debug(f"New screenshot size: {current_screenshot.shape[:2]}")
                else:
                    self.logger.warning(f"Retry {i+1}/{max_retries}: {template_name} not found")
                time.sleep(retry_interval)
        
        if max_retries == 1:
            self.logger.error(f"{template_name} not found")
        else:
            self.logger.error(f"Max retries reached: {template_name} not found")
        return None
    
    def match_images(self, screenshot, template_names, max_retries=10, retry_interval=1):
        for i in range(max_retries):
            best_score = -1
            best_match = (None, None)
            
            for template_name in template_names:
                if template_name in self.templates:
                    template = self.templates[template_name]
                    template_gray = self.templates_gray[template_name]
                    score, pos = self.match_image_scaled(screenshot, template, template_gray, self.threshold)
                    
                    if pos and score > best_score:
                        best_score = score
                        best_match = (template_name, pos)
            
            if best_match[0] is not None:
                self.logger.info(f"Match successful: {best_match[0]} at {best_match[1]}, score: {best_score:.4f}")
                return best_match
            
            if i < max_retries - 1:
                self.logger.warning(f"Retry {i+1}/{max_retries}: No templates found")
                time.sleep(retry_interval)
        
        self.logger.error(f"Max retries reached: No templates found")
        return (None, None)
