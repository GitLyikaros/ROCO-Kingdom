#!/usr/bin/env python3
from module.automation.base import AutomationBase
from module.base.image_recognition import ImageRecognition
from module.base.failure_tracker import FailureTracker
from module.base.exceptions import NetworkError, DeviceResponseError, AutomationError

class BrushMode(AutomationBase):
    def __init__(self, device=None, config=None, thread=None):
        super().__init__(device, config, thread)
        self.bow_interval = self.config.get('automation.bow_interval', 10)
        self.image_recognition = ImageRecognition(config=self.config)
        self.failure_tracker = FailureTracker()
        self.step13_count = 0
    
    def run(self):
        self.logger.info("Starting Auto Bow mode")
        
        while self.running:
            try:
                self.set_current_state("State 1: Start process")
                if not self.state1():
                    self.logger.error("State 1 failed, stopping program")
                    break
                
                self.set_current_state("State 2: Bow loop")
                if not self.state2():
                    self.logger.info("State 2 ended, restarting State 1")
                    continue
                    
            except Exception as e:
                if not self.handle_exception(e, "Auto Bow mode exception"):
                    self.logger.critical("Maximum failure count reached, stopping program")
                    break
                self.logger.info("Exception recovered, restarting State 1")
    
    def state1(self):
        self.logger.info("Entering State 1: Start process")
        
        while self.running:
            try:
                self.logger.info("Step 1.1: Matching action")
                screenshot = self.device.screenshot()
                if screenshot is None:
                    self.logger.error("Failed to get screenshot")
                    self.sleep(1)
                    continue
                
                action_pos = self.image_recognition.match_image(screenshot, 'action', max_retries=3, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if action_pos is not None:
                    self.logger.info("Step 1.2: Tapping action")
                    self.device.tap(action_pos[0], action_pos[1])
                    self.step13_count = 0
                    self.sleep(0.5)
                    self.reset_failure()
                    return True
                else:
                    self.logger.info("Step 1.3: Long press screen center for 5 seconds")
                    self.step13_count += 1
                    
                    if self.step13_count > 3:
                        self.logger.error("Step 1.3 enter count exceeded limit, stopping program")
                        return False
                    
                    screen_width = 1280
                    screen_height = 720
                    center_x = screen_width // 2
                    center_y = screen_height // 2
                    
                    self.device.tap(center_x, center_y)
                    self.sleep(5)
                    continue
            except Exception as e:
                if not self.handle_exception(e, "State 1 exception"):
                    return False
                continue
        
        return False
    
    def state2(self):
        self.logger.info("Entering State 2: Bow loop")
        
        first_cycle = True
        
        while self.running:
            try:
                self.device.adjust_screenshot_interval('normal')
                
                if first_cycle:
                    self.logger.info("Step 2.1: Matching bow0")
                    screenshot = self.device.screenshot()
                    if screenshot is None:
                        self.logger.error("Failed to get screenshot")
                        self.sleep(1)
                        continue
                    
                    bow0_pos = self.image_recognition.match_image(screenshot, 'bow0', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    
                    if bow0_pos is not None:
                        self.logger.info("Step 2.3: Tapping bow0")
                        self.device.tap(bow0_pos[0], bow0_pos[1])
                        self.failure_tracker.clear_all_failures()
                        self.reset_failure()
                        first_cycle = False
                        
                        self.logger.info(f"Step 2.4: Waiting {self.bow_interval} seconds")
                        self.device.adjust_screenshot_interval('waiting')
                        self.sleep(self.bow_interval)
                        continue
                    else:
                        self.logger.info("Step 2.1 failed, recording failure result")
                        self.failure_tracker.record_failure('step21')
                else:
                    self.failure_tracker.clear_all_failures()
                
                self.logger.info("Step 2.2: Matching bow")
                screenshot = self.device.screenshot()
                if screenshot is None:
                    self.logger.error("Failed to get screenshot")
                    self.sleep(1)
                    continue
                
                bow_pos = self.image_recognition.match_image(screenshot, 'bow', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if bow_pos is not None:
                    self.logger.info("Step 2.3: Tapping bow")
                    self.device.tap(bow_pos[0], bow_pos[1])
                    self.failure_tracker.clear_all_failures()
                    self.reset_failure()
                    
                    self.logger.info(f"Step 2.4: Waiting {self.bow_interval} seconds")
                    self.device.adjust_screenshot_interval('waiting')
                    self.sleep(self.bow_interval)
                    continue
                else:
                    self.logger.info("Step 2.2 failed, counting failure results")
                    self.failure_tracker.record_failure('step22')
                    
                    if self.failure_tracker.get_failure_count('step21') > 0 and self.failure_tracker.get_failure_count('step22') > 0:
                        self.logger.info("Step 2.1 and Step 2.2 failed consecutively, clearing failure records and starting State 1")
                        self.failure_tracker.clear_all_failures()
                        first_cycle = True
                        return False
                    
                    if self.failure_tracker.get_failure_count('step22') > 0:
                        self.logger.info("Only Step 2.2 failed, clearing failure records and starting Step 2.1")
                        self.failure_tracker.clear_all_failures()
                        first_cycle = True
                        continue
            except Exception as e:
                if not self.handle_exception(e, "State 2 exception"):
                    return False
                self.logger.info("Exception recovered, returning to Step 2.1")
                first_cycle = True
                self.failure_tracker.clear_all_failures()
                continue
        
        return True
